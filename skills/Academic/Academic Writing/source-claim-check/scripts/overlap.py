#!/usr/bin/env python3
"""overlap.py - word sequences a draft shares with its sources, plus a list of high-risk sentences.

  overlap.py DRAFT CORPUS_DIR [--min 6] [--five] [--risk] [--out report.md]

DRAFT: .docx (current view: pending deletions excluded), .md or .txt. Segments: paragraphs P<n>
(same numbering as redline.py dump) and table cells (T<t>.R<r>.C<c>/P<n>, .md tables too).
Reports every run of >= MIN identical words (default 6) shared with a source page; --five adds
5-word runs made almost only of content words. Runs inside quotation marks are marked 'quoted'.
--risk lists sentences with quotes, numbers or strong claims for a targeted check.
"""
import argparse, json, re, sys, unicodedata, zipfile
from pathlib import Path
from corpus import read_index

QUOTES = str.maketrans({chr(0x2019): "'", chr(0x2018): "'", chr(0x2013): '-', chr(0x2014): '-', chr(0xAD): ''})
QCHARS = {chr(c) for c in (0x22, 0x201C, 0x201D, 0x201E, 0xAB, 0xBB, 0x201F)}
STOP = set(('a an the and or but nor of to in on at by for with from as is are was were be been being that this '
            'these those it its their there which who whom whose what when where how than then so such not no '
            'can could may might must should would will shall do does did has have had into onto over under also '
            'more most less very both each other between within without about across through per via '
            'der die das den dem des ein eine einer eines einem einen und oder aber nicht kein keine zu im in am '
            'an auf aus bei mit nach von vor für über unter durch als wie dass ist sind war waren wird werden '
            'wurde wurden hat haben auch sich es sie er wir ihr ihre ihren sein seine dies diese dieser dieses '
            'zum zur bzw sowie so nur noch schon sehr mehr weniger zwischen ohne gegen um bis').split())
STRONG = re.compile(r'\b(significant(ly)?|caus(e|es|ed|ing)|lead(s)? to|led to|result(s|ed)? in|prove[sn]?|'
                    r'demonstrat\w+|all|none|never|always|most|majority|first|only|unique(ly)?|increas\w+|'
                    r'decreas\w+|more than|less than|signifikant\w*|führ(t|en) zu|verursach\w+|belegt|beweis\w+|'
                    r'alle|keine|nie|immer|meisten|mehrheit|erstmals|einzig\w*|mehr als|weniger als)\b', re.I)

def tokens(text, dehyphen=False):
    t = unicodedata.normalize('NFKC', text).translate(QUOTES)
    if dehyphen:
        t = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', t)
    return [(m.group(0).lower(), m.start(), m.end()) for m in re.finditer(r"\w+(?:['-]\w+)*", t)], t

def docx_segments(path):
    W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'; q = lambda x: '{%s}%s' % (W, x)
    from lxml import etree
    with zipfile.ZipFile(path) as z:
        body = etree.fromstring(z.read('word/document.xml')).find(q('body'))
    tables = list(body.iter(q('tbl'))); out = []
    for n, p in enumerate(body.iter(q('p'))):
        parts = []
        for t in p.iter(q('t'), q('tab'), q('br')):
            if t.tag != q('t') and t.getparent().tag != q('r'):
                continue
            anc = list(t.iterancestors())
            stop = anc.index(p) if p in anc else len(anc)
            if any(a.tag in (q('del'), q('moveFrom'), q('p')) for a in anc[:stop]):
                continue
            parts.append(t.text or '' if t.tag == q('t') else ' ')
        tc = next((a for a in p.iterancestors() if a.tag == q('tc')), None)
        sid = 'P%d' % n
        if tc is not None:
            tr = tc.getparent(); tbl = next(a for a in tc.iterancestors() if a.tag == q('tbl'))
            rows = [r for r in tbl if r.tag == q('tr')]
            sid = 'T%d.R%d.C%d/P%d' % (tables.index(tbl) + 1, rows.index(tr) + 1,
                                       [c for c in tr if c.tag == q('tc')].index(tc) + 1, n)
        if ''.join(parts).strip():
            out.append((sid, ''.join(parts)))
    return out

def text_segments(path):
    out, t = [], 0
    for n, block in enumerate(re.split(r'\n\s*\n', Path(path).read_text(encoding='utf-8')), 1):
        rows = [r for r in block.splitlines() if r.strip().startswith('|')]
        if rows and len(rows) == len(block.strip().splitlines()):
            t += 1
            for r, row in enumerate([r for r in rows if not re.fullmatch(r'[\s|:-]+', r)], 1):
                for c, cell in enumerate(row.strip().strip('|').split('|'), 1):
                    if cell.strip():
                        out.append(('T%d.R%d.C%d' % (t, r, c), cell.strip()))
        elif block.strip():
            out.append(('P%d' % n, block.strip()))
    return out

def load_corpus(cdir):
    idx = read_index(cdir)
    pages, grams = {}, {}
    for d in idx:
        txt = (Path(cdir) / (d + '.pages.txt')).read_text(encoding='utf-8')
        for k, pt in enumerate(re.split(r'^=== PDF p\. \d+ ===$', txt, flags=re.M)[1:], 1):
            toks = [w for w, _, _ in tokens(pt, dehyphen=True)[0]]
            pages[(d, k)] = toks
            for i in range(len(toks) - 4):
                grams.setdefault(hash(tuple(toks[i:i + 5])), []).append((d, k, i))
    return idx, pages, grams

def label(idx, d, k):
    off = idx[d].get('offset')
    return 'p. %d (PDF p. %d)' % (k + off, k) if off is not None else 'PDF p. %d' % k

def striking(words):
    return sum(w in STOP for w in words) <= 1 and sum(len(w) >= 4 and not w.isdigit() for w in words) >= 3

def quoted(text, start):
    return sum(ch in QCHARS for ch in text[:start]) % 2 == 1

def scan(segs, idx, pages, grams, minlen, five):
    found = []
    for sid, raw in segs:
        toks, text = tokens(raw); words = [w for w, _, _ in toks]; i = 0
        while i <= len(words) - 5:
            best = None
            for d, k, pos in grams.get(hash(tuple(words[i:i + 5])), []):
                src = pages[(d, k)]
                if src[pos:pos + 5] != words[i:i + 5]:
                    continue
                L = 5
                while i + L < len(words) and pos + L < len(src) and words[i + L] == src[pos + L]:
                    L += 1
                if best is None or L > best[0]:
                    best = (L, d, k)
            if best and (best[0] >= minlen or (five and striking(words[i:i + 5]))):
                L, d, k = best; s, e = toks[i][1], toks[i + L - 1][2]
                found.append({'segment': sid, 'words': L, 'text': text[s:e], 'source': d, 'page': label(idx, d, k),
                              'status': 'quoted' if quoted(text, s) else 'unquoted' if L >= minlen else 'striking 5-word'})
                i += L
            else:
                i += 1
    return found

SENT = re.compile(r'(?<=[.!?])\s+(?=[A-Z' + chr(0xC4) + chr(0xD6) + chr(0xDC) + '"' + chr(0x201E) + chr(0x201C) + '(])')

def risk(segs):
    out = []
    for sid, raw in segs:
        for snt in re.split(SENT, raw):
            bare = re.sub(r'\([^()]*\b(?:1[89]|20)\d\d[a-z]?\b[^()]*\)|\b(?:1[89]|20)\d\d[a-z]?\b', '', snt)
            why = [w for w, hit in (('quotation', any(c in QCHARS for c in snt)), ('number', re.search(r'\d', bare)),
                                    ('strong claim', STRONG.search(snt))) if hit]
            if why and len(snt.split()) > 4:
                out.append({'segment': sid, 'why': ', '.join(why), 'sentence': snt.strip()})
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('draft'); ap.add_argument('corpus')
    ap.add_argument('--min', type=int, default=6); ap.add_argument('--five', action='store_true')
    ap.add_argument('--risk', action='store_true'); ap.add_argument('--out')
    a = ap.parse_args()
    segs = docx_segments(a.draft) if a.draft.lower().endswith('.docx') else text_segments(a.draft)
    idx, pages, grams = load_corpus(a.corpus)
    hits = scan(segs, idx, pages, grams, a.min, a.five)
    lines = ['# Word-sequence scan: %s' % Path(a.draft).name, '',
             '%d segments, %d sources, threshold %d words%s. Hits: %d (unquoted %d, quoted %d, 5-word %d).' % (
                 len(segs), len(idx), a.min, ' + striking 5-word runs' if a.five else '', len(hits),
                 sum(h['status'] == 'unquoted' for h in hits), sum(h['status'] == 'quoted' for h in hits),
                 sum(h['status'] == 'striking 5-word' for h in hits)), '',
             '| Location | Words | Status | Source | Page | Run in the draft |', '|---|---|---|---|---|---|']
    lines += ['| %s | %d | %s | %s | %s | %s |' % (h['segment'], h['words'], h['status'], h['source'], h['page'],
                                                  h['text'].replace('|', '/')) for h in hits]
    if a.risk:
        rs = risk(segs)
        lines += ['', '## Risk sentences (%d)' % len(rs), '', '| Location | Reason | Sentence |', '|---|---|---|']
        lines += ['| %s | %s | %s |' % (r['segment'], r['why'], r['sentence'].replace('|', '/')) for r in rs]
    rep = '\n'.join(lines) + '\n'
    if a.out:
        Path(a.out).write_text(rep, encoding='utf-8')
        Path(a.out).with_suffix('.json').write_text(json.dumps(hits, ensure_ascii=False, indent=1), encoding='utf-8')
    print(rep if not a.out else lines[2])
    return 0

if __name__ == '__main__':
    sys.exit(main())
