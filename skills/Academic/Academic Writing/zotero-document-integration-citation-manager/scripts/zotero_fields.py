#!/usr/bin/env python3
"""zotero_fields.py - inventory and cross-check of Zotero citations in a .docx (read-only). Needs lxml.

  zotero_fields.py IN.docx [--collection ITEMS.json] [--out REPORT.json]

Reports citation fields and the unique works they cite, citations whose visible text no longer
matches the stored plainCitation (edited by hand: Zotero asks or overwrites on refresh), broken
field codes, the bibliography field with its entry count and 'uncited' list, same author-year
labels used for different works, author-year citations written as plain text outside any field,
and with --collection the difference between cited works and a Zotero collection.
ITEMS.json: list of objects with "key" (or "uri") and optionally "title", e.g. from the Zotero MCP.
Pending tracked deletions are excluded; fields inside pending insertions are counted separately.
"""
import argparse, json, re, sys, zipfile
from collections import Counter, defaultdict
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q = lambda t: '{%s}%s' % (W, t)
CITE = re.compile(r"\b[A-ZÄÖÜ][\w'-]+(?: et al\.)?(?:,? (?:&|and|und) [A-ZÄÖÜ][\w'-]+)? \((?:19|20)\d\d[a-z]?[,;)]"
                  r"|\([A-ZÄÖÜ][\w'-]+(?: et al\.)?(?:,? (?:&|and|und) [A-ZÄÖÜ][\w'-]+)?, (?:19|20)\d\d[a-z]?\b")

def flat(s):
    return re.sub(r'\s+', ' ', (s or '').replace(chr(0xA0), ' ')).strip()

def key_of(uri):
    return str(uri).rstrip('/').split('/')[-1]

def inside(el, tag):
    return any(a.tag == q(tag) for a in el.iterancestors())

def scan(path):
    with zipfile.ZipFile(path) as z:
        body = etree.fromstring(z.read('word/document.xml')).find(q('body'))
    paras = list(body.iter(q('p'))); pidx = {p: i for i, p in enumerate(paras)}
    fields, stack, plain = [], [], defaultdict(str)
    for r in body.iter(q('r')):
        if inside(r, 'del') or inside(r, 'moveFrom'):
            continue
        p = next((a for a in r.iterancestors() if a.tag == q('p')), None)
        for c in r:
            if c.tag == q('fldChar'):
                kind = c.get(q('fldCharType'))
                if kind == 'begin':
                    stack.append({'instr': '', 'result': '', 'paras': [], 'pending_insert': inside(r, 'ins'),
                                  'state': 'instr', 'start': pidx.get(p)})
                elif kind == 'separate' and stack:
                    stack[-1]['state'] = 'result'
                elif kind == 'end' and stack:
                    fields.append(stack.pop())
            elif c.tag == q('instrText') and stack and stack[-1]['state'] == 'instr':
                stack[-1]['instr'] += c.text or ''
            elif c.tag in (q('t'), q('tab')):
                txt = (c.text or '') if c.tag == q('t') else ' '
                if stack:
                    for f in stack:
                        if f['state'] == 'result':
                            f['result'] += txt
                            if p is not None and pidx[p] not in f['paras']:
                                f['paras'].append(pidx[p])
                elif p is not None:
                    plain[pidx[p]] += txt
    return fields, plain, len(stack)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('docx'); ap.add_argument('--collection'); ap.add_argument('--out')
    a = ap.parse_args()
    fields, plain, unclosed = scan(a.docx)
    cites, bibs, broken, edited, occ, meta = [], [], [], [], Counter(), {}
    for n, f in enumerate(fields):
        code = f['instr'].strip()
        if 'ZOTERO_ITEM' in code:
            try:
                data, end = json.JSONDecoder().raw_decode(code[code.index('{'):])
            except ValueError as ex:
                broken.append({'field': n, 'paragraph': f['start'], 'error': str(ex)[:80], 'text': flat(f['result'])[:80]})
                continue
            rest = code[code.index('{') + end:].strip()
            if rest:                                   # complete JSON followed by stray text: damaged code
                broken.append({'field': n, 'paragraph': f['start'], 'error': 'text after the JSON',
                               'stray': rest[:60], 'text': flat(f['result'])[:80]})
            cites.append(f)
            props = data.get('properties', {})
            shown, stored = flat(f['result']), flat(props.get('plainCitation'))
            if stored and shown != stored or props.get('dontUpdate'):
                edited.append({'field': n, 'paragraph': f['start'], 'shown': shown[:120], 'stored': stored[:120],
                               'dontUpdate': bool(props.get('dontUpdate'))})
            for it in data.get('citationItems', []):
                uris = it.get('uris') or it.get('uri') or [it.get('id')]
                k = key_of(uris[0]); occ[k] += 1
                d = it.get('itemData', {})
                year = ((d.get('issued') or {}).get('date-parts') or [['']])[0][0]
                a0 = (d.get('author') or d.get('editor') or [{}])[0]
                first = a0.get('family') or a0.get('literal') or '(no author)'
                meta.setdefault(k, {'title': d.get('title', ''), 'first_author': first, 'year': year,
                                    'pending_insert': f['pending_insert']})
        elif 'ZOTERO_BIBL' in code:
            try:
                bdata = json.loads(code[code.index('{'):code.rindex('}') + 1]) if '{' in code else {}
            except ValueError:
                bdata = {'parse_error': True}
            entries = [i for i in f['paras'] if i is not None]
            bibs.append({'field': n, 'first_paragraph': f['start'], 'entries': len(entries),
                         'uncited': bdata.get('uncited', []), 'omitted': bdata.get('omitted', []),
                         'parse_error': bdata.get('parse_error', False)})
    labels = defaultdict(set)
    for k, m in meta.items():
        labels[(m['first_author'], str(m['year']))].add(k)
    same = [{'label': '%s %s' % lab, 'keys': sorted(ks), 'titles': [meta[k]['title'][:70] for k in sorted(ks)]}
            for lab, ks in labels.items() if len(ks) > 1]
    loose = [{'paragraph': i, 'match': m.group(0)} for i, t in sorted(plain.items()) for m in CITE.finditer(t)]
    rep = {'citation_fields': len(cites), 'citation_occurrences': sum(occ.values()), 'cited_works': len(occ),
           'fields_in_pending_insertions': sum(1 for f in cites if f['pending_insert']),
           'broken_citation_codes': broken, 'edited_citations': edited, 'unclosed_fields': unclosed,
           'bibliography_fields': bibs, 'same_author_year_different_works': same,
           'plain_text_citations': {'count': len(loose), 'examples': loose[:30]}}
    if bibs:
        rep['bibliography_vs_cited'] = {'bibliography_entries': bibs[0]['entries'], 'cited_works': len(occ),
                                        'uncited_listed': len(bibs[0]['uncited'])}
    if a.collection:
        items = json.load(open(a.collection, encoding='utf-8'))
        coll = {key_of(x.get('key') or x.get('uri')): x.get('title', '') for x in items}
        rep['cited_not_in_collection'] = [{'key': k, 'title': meta[k]['title'][:80]} for k in sorted(set(occ) - set(coll))]
        rep['collection_not_cited'] = [{'key': k, 'title': coll[k][:80]} for k in sorted(set(coll) - set(occ))]
    rep['works'] = {k: dict(meta[k], occurrences=occ[k]) for k in sorted(occ, key=lambda k: (-occ[k], k))}
    txt = json.dumps(rep, ensure_ascii=False, indent=1)
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(txt)
    summary = {k: (len(v) if isinstance(v, list) else v) for k, v in rep.items() if k not in ('works', 'plain_text_citations')}
    summary['plain_text_citations'] = rep['plain_text_citations']['count']
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    problems = broken or edited or unclosed or same or loose or rep.get('cited_not_in_collection')
    return 1 if problems else 0

if __name__ == '__main__':
    sys.exit(main())
