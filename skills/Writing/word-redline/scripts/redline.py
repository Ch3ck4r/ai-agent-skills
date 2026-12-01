#!/usr/bin/env python3
"""redline.py - tracked-change edits in .docx, with built-in checks. Needs lxml.

  dump  IN.docx [--grep TEXT]                      paragraphs as the editor sees them
  info  IN.docx                                    names in the file (last saved by, revision authors)
  apply IN.docx OPS.json OUT.docx --author NAME    write tracked changes, refuse unsafe spans
  check IN.docx OUT.docx --author NAME --min-id FIRST --max-id LAST [--expected OUT.docx.expected.json]
                                                   reject = IN, accept = expected, structure kept
  textcheck --accepted A.txt --expected E.json [--report REP.json] [--rejected R.txt --rejected-base RB.txt]
            [--scan OUT.pdf.txt --scan-base BASE.pdf.txt]
                                                   same goals on text exports (pandoc, Word)

Protected (never edited, reported as refused): field codes and results (Zotero, REF, TOC),
hyperlinks, other revisions, footnote/comment references, drawings, bookmarks inside a span.
"""
import argparse, copy, datetime, itertools, json, os, re, sys, tempfile, zipfile
from collections import Counter
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
XS = '{http://www.w3.org/XML/1998/namespace}space'
q = lambda t: '{%s}%s' % (W, t)
BAR = chr(0xFFFC)                      # one placeholder per protected element
LB, RB = chr(0x27E6), chr(0x27E7)
NORM = {0xa0: ' ', 0x202f: ' ', 0x2009: ' ', 0x2007: ' '}
MARK = {q(x) for x in 'proofErr bookmarkStart bookmarkEnd commentRangeStart commentRangeEnd permStart permEnd'.split()}
ORDER = [q(x) for x in ('rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint '
         'noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd '
         'fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath').split()]

def load(path):
    with zipfile.ZipFile(path) as z:
        return etree.fromstring(z.read('word/document.xml'))

def all_ids(path):
    used = set()
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            if n.startswith('word/') and n.endswith('.xml'):
                used.update(int(v) for v in re.findall(rb'w:id="(-?\d+)"', z.read(n)))
    return used

def same_file(a, b):
    """True when a and b name the same file, also under different spellings of the path."""
    try:
        if os.path.exists(a) and os.path.exists(b) and os.path.samefile(a, b):
            return True
    except OSError:
        pass
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))

def save(src, root, out):
    """Write OUT next to its final place first, then replace it in one step; IN is never opened for writing."""
    if same_file(src, out):
        raise SystemExit('error: OUT is the input file (%s). Write to a copy and replace the original '
                         'only after the checks.' % out)
    data = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
    fd, tmp = tempfile.mkstemp(prefix='.redline-', suffix='.docx', dir=os.path.dirname(os.path.abspath(out)))
    os.close(fd)
    try:
        with zipfile.ZipFile(src) as zi, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
            for it in zi.infolist():
                zo.writestr(it, data if it.filename == 'word/document.xml' else zi.read(it.filename))
        try:
            mode = os.stat(out).st_mode & 0o7777
        except FileNotFoundError:
            mask = os.umask(0)
            os.umask(mask)
            mode = 0o666 & ~mask
        os.chmod(tmp, mode)
        os.replace(tmp, out)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)

def field_runs(body):
    inside, depth = set(), 0
    for r in body.iter(q('r')):
        kinds = [f.get(q('fldCharType')) for f in r.findall(q('fldChar'))]
        if depth or kinds or r.find(q('instrText')) is not None:
            inside.add(r)
        for k in kinds:
            depth = depth + 1 if k == 'begin' else max(0, depth - 1) if k == 'end' else depth
    return inside

def run_text(r):
    return ''.join(t.text or '' for t in r.findall(q('t')))

def model(p, infield):
    """Editable text of a paragraph: protected elements appear as one BAR character."""
    s, items, pos = [], [], 0
    for ch in p:
        if ch.tag == q('pPr'):
            continue
        if ch.tag == q('r') and ch not in infield:
            kids = [k for k in ch if k.tag != q('rPr')]
            if kids and all(k.tag in (q('t'), q('lastRenderedPageBreak')) for k in kids) \
                    and any(k.tag == q('t') for k in kids):
                t = run_text(ch); items.append(('text', ch, pos, pos + len(t))); s.append(t); pos += len(t)
                continue
            if all(k.tag == q('lastRenderedPageBreak') for k in kids):
                items.append(('mark', ch, pos, pos)); continue
        if ch.tag in MARK:
            items.append(('mark', ch, pos, pos)); continue
        items.append(('bar', ch, pos, pos + 1)); s.append(BAR); pos += 1
    return ''.join(s), items

def vis(p):
    """Text a reader sees in the current view (deleted text excluded, nested paragraphs skipped)."""
    out = []
    for t in p.iter(q('t'), q('tab'), q('br'), q('cr')):
        if t.tag != q('t') and t.getparent().tag != q('r'):
            continue                                   # tab stops in pPr are not text
        for a in t.iterancestors():
            if a is p:
                out.append(t.text or '' if t.tag == q('t') else '\t' if t.tag == q('tab') else '\n'); break
            if a.tag in (q('del'), q('moveFrom'), q('p')):
                break
    return ''.join(out)

def norm(s):
    return s.translate(NORM)

def hits(text, needle):
    text, needle, out, i = norm(text), norm(needle), [], 0
    while needle:
        i = text.find(needle, i)
        if i < 0: break
        out.append(i); i += 1
    return out

def el(tag, **attrs):
    e = etree.Element(q(tag))
    for k, v in attrs.items():
        e.set(q(k), str(v))
    return e

def mkrun(src, rpr, text, deleted=False):
    r = etree.Element(q('r'), dict(src.attrib))
    if rpr is not None:
        r.append(copy.deepcopy(rpr))
    t = etree.SubElement(r, q('delText' if deleted else 't')); t.set(XS, 'preserve'); t.text = text
    return r

def set_flag(rpr, name, val, had):
    for x in rpr.findall(q(name)):
        rpr.remove(x)
    if not val and not had:
        return
    new = el(name) if val else el(name, val='0')
    k = ORDER.index(q(name))
    for i, c in enumerate(rpr):
        if c.tag == q('rPrChange') or (c.tag in ORDER and ORDER.index(c.tag) > k):
            rpr.insert(i, new); return
    rpr.append(new)

def segments(v):
    return [{'t': v}] if isinstance(v, str) else list(v)

def mkins(segs, base, ctx):
    ins = el('ins', id=next(ctx['ids']), author=ctx['author'], date=ctx['date'])
    for sg in segs:
        rpr = copy.deepcopy(base) if base is not None else el('rPr')
        for x in rpr.findall(q('rPrChange')):
            rpr.remove(x)
        for flag, pair in (('i', ('i', 'iCs')), ('b', ('b', 'bCs'))):
            if flag in sg:
                for n in pair:
                    set_flag(rpr, n, bool(sg[flag]), rpr.find(q(n)) is not None)
        r = el('r')
        if len(rpr):
            r.append(rpr)
        t = etree.SubElement(r, q('t')); t.set(XS, 'preserve'); t.text = sg['t']
        ins.append(r)
    return ins

def swap(old, new):
    parent = old.getparent(); i = parent.index(old); parent.remove(old)
    for k, n in enumerate(new):
        parent.insert(i + k, n)

class Doc:
    def __init__(self, path, author, date):
        self.root = load(path); self.body = self.root.find(q('body'))
        self.used = all_ids(path); self.last_id = 0
        self.first_id = max([i for i in self.used if i < 10 ** 7] or [0]) + 1
        self.ctx = {'ids': self._ids(), 'author': author, 'date': date}
        self.bm = {b.get(q('id')): b.get(q('name')) for b in self.body.iter(q('bookmarkStart'))}
        self.infield = field_runs(self.body); self._mt = {}
        self.refresh()
        self.expected = [vis(p) for p in self.paras]
        self.changed = [False] * len(self.expected)

    def _ids(self):
        for i in itertools.count(self.first_id):
            if i not in self.used:
                self.last_id = i
                yield i

    def refresh(self, *touched):
        for p in touched:
            self._mt.pop(p, None)
        self.paras = list(self.body.iter(q('p')))

    def mtext(self, p):
        if p not in self._mt:
            self._mt[p] = model(p, self.infield)[0]
        return self._mt[p]

    def locate(self, needle, editable=True):
        """Unique paragraph and position of needle, in editable text and in reader text."""
        ph = [(i, h) for i, t in enumerate(self.expected) if t is not None for h in hits(t, needle)]
        if len(ph) != 1:
            raise ValueError('text occurs %d times in the document (must be exactly once)' % len(ph))
        if not editable:
            return ph[0][0], None, ph[0][1]
        mh = [(i, h) for i, p in enumerate(self.paras) for h in hits(self.mtext(p), needle)]
        if len(mh) != 1 or mh[0][0] != ph[0][0]:
            raise ValueError('text crosses a protected element (field, link, revision, reference)')
        return mh[0][0], mh[0][1], ph[0][1]

    def check_span(self, items, s, e):
        for kind, x, a, _ in items:
            if kind == 'mark' and s < a < e and x.tag in (q('bookmarkStart'), q('bookmarkEnd')):
                if self.bm.get(x.get(q('id'))) != '_GoBack':
                    raise ValueError('a bookmark (cross-reference target) starts or ends inside the span')

    def replace(self, op):
        find, new = op['find'], op.get('replace', '')
        ctxt = op.get('context') or find
        if not find or find not in ctxt or ctxt.count(find) != 1:
            raise ValueError('"find" must be non-empty and occur exactly once inside "context"')
        i, mpos, ppos = self.locate(ctxt)
        off = norm(ctxt).find(norm(find)); s, e = mpos + off, mpos + off + len(find)
        p = self.paras[i]; text, items = model(p, self.infield); self.check_span(items, s, e)
        cov = [it for it in items if it[0] == 'text' and it[2] < e and it[3] > s]
        segs = segments(new) if new else []
        base = cov[0][1].find(q('rPr'))
        for k, (_, r, a, b) in enumerate(cov):
            t, rpr = run_text(r), r.find(q('rPr')); ls, le = max(s, a) - a, min(e, b) - a
            out = [mkrun(r, rpr, t[:ls])] if t[:ls] else []
            if t[ls:le]:
                d = el('del', id=next(self.ctx['ids']), author=self.ctx['author'], date=self.ctx['date'])
                d.append(mkrun(r, rpr, t[ls:le], deleted=True)); out.append(d)
            if k == len(cov) - 1 and segs:
                out.append(mkins(segs, base, self.ctx))
            if t[le:]:
                out.append(mkrun(r, rpr, t[le:]))
            swap(r, out)
        t0 = self.expected[i]; ps = ppos + off
        self.expected[i] = t0[:ps] + ''.join(x['t'] for x in segs) + t0[ps + len(find):]
        self.changed[i] = True; self.refresh(p)
        return i

    def insert(self, op):
        after = 'after' in op; anchor = op['after'] if after else op['before']
        i, mpos, ppos = self.locate(anchor)
        pos, ppos2 = (mpos + len(anchor), ppos + len(anchor)) if after else (mpos, ppos)
        p = self.paras[i]; _, items = model(p, self.infield)
        tgt = [it for it in items if it[0] == 'text' and ((it[2] < pos <= it[3]) if after else (it[2] <= pos < it[3]))]
        if not tgt:
            raise ValueError('insertion point is not inside editable text')
        _, r, a, b = tgt[0]; t, rpr = run_text(r), r.find(q('rPr')); cut = pos - a
        segs = segments(op['insert'])
        out = ([mkrun(r, rpr, t[:cut])] if t[:cut] else []) + [mkins(segs, rpr, self.ctx)] + \
              ([mkrun(r, rpr, t[cut:])] if t[cut:] else [])
        swap(r, out)
        t0 = self.expected[i]
        self.expected[i] = t0[:ppos2] + ''.join(x['t'] for x in segs) + t0[ppos2:]
        self.changed[i] = True; self.refresh(p)
        return i

    def mark_para(self, p, kind):
        ppr = p.find(q('pPr'))
        if ppr is None:
            ppr = el('pPr'); p.insert(0, ppr)
        rpr = ppr.find(q('rPr'))
        if rpr is None:
            rpr = el('rPr'); tail = [c for c in ppr if c.tag in (q('sectPr'), q('pPrChange'))]
            ppr.insert(ppr.index(tail[0]), rpr) if tail else ppr.append(rpr)
        rpr.insert(0, el(kind, id=next(self.ctx['ids']), author=self.ctx['author'], date=self.ctx['date']))

    def new_paragraph(self, op):
        after = 'paragraph_after' in op; anchor = op['paragraph_after'] if after else op['paragraph_before']
        i, _, _ = self.locate(anchor, editable=False); p = self.paras[i]
        like = self.paras[self.locate(op['like'], editable=False)[0]] if op.get('like') else p
        src = like.find(q('pPr'))
        ppr = copy.deepcopy(src) if src is not None else el('pPr')
        for x in ppr.findall(q('sectPr')) + ppr.findall(q('pPrChange')):
            ppr.remove(x)
        prpr = ppr.find(q('rPr'))
        if prpr is not None:
            for x in prpr.findall(q('ins')) + prpr.findall(q('del')):
                prpr.remove(x)
        segs = segments(op['insert'])
        np_ = el('p'); np_.append(ppr)
        base = next((x.find(q('rPr')) for k, x, _, _ in model(like, self.infield)[1] if k == 'text'), None)
        np_.append(mkins(segs, base, self.ctx))
        nxt = p.getnext() if after else p
        if nxt is not None and nxt.tag == q('p'):
            self.mark_para(np_, 'ins'); nxt.addprevious(np_)          # new paragraph owns the new mark
        else:                                                          # P is last in its cell/section
            if op.get('like'):
                raise ValueError('"like" is not possible after the last paragraph of a cell or section')
            pp = p.find(q('pPr'))
            if pp is not None and pp.find(q('sectPr')) is not None:
                raise ValueError('paragraph ends a section; insert before the next paragraph instead')
            self.mark_para(p, 'ins'); p.addnext(np_)                  # P's mark becomes the new one
        self.refresh(p)
        j = self.paras.index(np_)
        self.expected.insert(j, ''.join(x['t'] for x in segs)); self.changed.insert(j, True)
        return j

    def delete_paragraph(self, op):
        i, _, _ = self.locate(op['delete_paragraph'], editable=False); p = self.paras[i]
        _, items = model(p, self.infield)
        if any(k == 'bar' for k, *_ in items):
            raise ValueError('paragraph contains protected elements; delete its text with "find" instead')
        nxt = p.getnext()
        if nxt is None or nxt.tag != q('p'):
            raise ValueError('last paragraph before a table, section end or cell end cannot lose its mark')
        for kind, r, _, _ in items:
            if kind == 'text':
                d = el('del', id=next(self.ctx['ids']), author=self.ctx['author'], date=self.ctx['date'])
                d.append(mkrun(r, r.find(q('rPr')), run_text(r), deleted=True)); swap(r, [d])
        self.mark_para(p, 'del'); self.expected[i] = None
        self.changed[i] = True; self.refresh(p)
        return i

    def apply(self, ops):
        results = []
        for n, op in enumerate(ops):
            fn = (self.replace if 'find' in op else self.insert if ('after' in op or 'before' in op)
                  else self.new_paragraph if ('paragraph_after' in op or 'paragraph_before' in op)
                  else self.delete_paragraph if 'delete_paragraph' in op else None)
            try:
                if fn is None:
                    raise ValueError('unknown operation')
                i = fn(op)
                results.append({'op': n, 'status': 'applied', 'paragraph': i, 'note': op.get('note', '')})
            except (ValueError, KeyError) as ex:
                results.append({'op': n, 'status': 'refused', 'reason': str(ex), 'op_text': op})
        return results

# ---------- views and checks ----------
def own(e, author, min_id):
    i = int(e.get(q('id'), '0'))
    return e.get(q('author')) == author and i >= min_id and (MAXID is None or i <= MAXID)

MAXID = None

def mark_of(p, kind, author, min_id):
    ppr = p.find(q('pPr')); rpr = ppr.find(q('rPr')) if ppr is not None else None
    return next((x for x in (rpr if rpr is not None else []) if x.tag == q(kind) and own(x, author, min_id)), None)

def merge_into_next(p):
    nxt = p.getnext()
    if nxt is None or nxt.tag != q('p'):
        return False
    content = [c for c in p if c.tag != q('pPr')]
    at = 1 if (len(nxt) and nxt[0].tag == q('pPr')) else 0
    for k, c in enumerate(content):
        nxt.insert(at + k, c)
    p.getparent().remove(p)
    return True

def view(root, author, min_id, accept):
    body = copy.deepcopy(root.find(q('body')))
    drop, keep = ('del', 'ins') if accept else ('ins', 'del')
    for x in [x for x in body.iter(q(drop)) if own(x, author, min_id) and x.getparent().tag != q('rPr')]:
        x.getparent().remove(x)
    for x in [x for x in body.iter(q(keep)) if own(x, author, min_id) and x.getparent().tag != q('rPr')]:
        for t in x.iter(q('delText')):
            t.tag = q('t')
        swap(x, list(x))
    for p in list(body.iter(q('p'))):
        m = mark_of(p, drop, author, min_id)       # paragraph mark that disappears in this view
        k = mark_of(p, keep, author, min_id)
        if k is not None:
            k.getparent().remove(k)
        if m is not None:
            m.getparent().remove(m)
            merge_into_next(p)
    return body

def ser(e):
    s = etree.tostring(e, encoding='unicode')
    return re.sub(r'\sxmlns(:\w+)?="[^"]*"', '', s)

def canon(p):
    toks = []
    for ch in p:
        if ch.tag == q('pPr'):
            c = copy.deepcopy(ch)
            for r in c.findall(q('rPr')):
                if len(r) == 0: c.remove(r)
            if len(c): toks.append(('pPr', ser(c)))
            continue
        if ch.tag == q('r'):
            rpr = ch.find(q('rPr')); rk = ser(rpr) if rpr is not None and len(rpr) else ''
            kids = [k for k in ch if k.tag not in (q('rPr'), q('lastRenderedPageBreak'))]
            if not kids:
                continue
            if all(k.tag == q('t') for k in kids):
                t = ''.join(k.text or '' for k in kids)
                if toks and toks[-1][0] == 'r' and toks[-1][1] == rk:
                    toks[-1] = ('r', rk, toks[-1][2] + t)
                else:
                    toks.append(('r', rk, t))
                continue
            toks.append(('x', rk, ''.join(ser(k) for k in kids))); continue
        toks.append(('x', ser(ch)))
    return toks

def fields(body):
    out, cur, depth = [], None, 0
    for r in body.iter(q('r')):
        for c in r:
            if c.tag == q('fldChar'):
                k = c.get(q('fldCharType'))
                if k == 'begin':
                    depth += 1
                    if depth == 1: cur = []
                elif k in ('separate', 'end') and depth == 1 and cur is not None:
                    out.append(''.join(cur).strip()); cur = None
                if k == 'end': depth = max(0, depth - 1)
            elif c.tag in (q('instrText'), q('delInstrText')) and cur is not None:
                cur.append(c.text or '')
    return out

def structure(body, author, min_id):
    names = [b.get(q('name')) for b in body.iter(q('bookmarkStart'))]
    return {
        'field_codes': fields(body),
        'bookmarks': sorted(names),
        'comment_anchors': sorted(x.get(q('id')) for x in body.iter(q('commentRangeStart'))),
        'comment_refs': sorted(x.get(q('id')) for x in body.iter(q('commentReference'))),
        'footnote_refs': sorted(x.get(q('id')) for x in body.iter(q('footnoteReference'), q('endnoteReference'))),
        'hyperlinks': sorted((h.get(q('anchor')) or '') + '|' + (h.get('{http://schemas.openxmlformats.org/'
                             'officeDocument/2006/relationships}id') or '') for h in body.iter(q('hyperlink'))),
        'drawings': sum(1 for _ in body.iter(q('drawing'))),
        'other_revisions': sorted('%s:%s' % (x.tag.split('}')[1], x.get(q('author')))
                                  for x in body.iter(q('ins'), q('del'), q('moveFrom'), q('moveTo'))
                                  if not own(x, author, min_id)),
    }

def xref_targets(body):
    names = {b.get(q('name')) for b in body.iter(q('bookmarkStart'))}
    want = [m.group(2) for f in fields(body) for m in [re.match(r'(REF|PAGEREF|NOTEREF)\s+(\S+)', f)] if m]
    want += [h.get(q('anchor')) for h in body.iter(q('hyperlink')) if h.get(q('anchor'))]
    return sorted({w for w in want if w not in names})

def check(orig, out, author, min_id, expected):
    o_root, n_root = load(orig), load(out)
    o_body = o_root.find(q('body'))
    rej, acc = view(n_root, author, min_id, False), view(n_root, author, min_id, True)
    op_, rp = list(o_body.iter(q('p'))), list(rej.iter(q('p')))
    rep = {'author': author, 'min_id': min_id}
    rep['reject_equals_original'] = len(op_) == len(rp) and all(canon(a) == canon(b) for a, b in zip(op_, rp))
    if not rep['reject_equals_original']:
        rep['reject_mismatch'] = ([i for i, (a, b) in enumerate(zip(op_, rp)) if canon(a) != canon(b)][:20]
                                  if len(op_) == len(rp) else 'paragraph count %d vs %d' % (len(op_), len(rp)))
    at = [vis(p) for p in acc.iter(q('p'))]
    if expected is not None:
        ex = [t for t in expected if t is not None]
        rep['accept_equals_expected'] = at == ex
        if at != ex:
            rep['accept_mismatch'] = ([{'p': i, 'got': a, 'want': b} for i, (a, b) in enumerate(zip(at, ex)) if a != b][:10]
                                      if len(at) == len(ex) else 'paragraph count %d vs %d' % (len(at), len(ex)))
    so, sn, sa = structure(o_body, author, min_id), structure(n_root.find(q('body')), author, min_id), structure(acc, author, min_id)
    rep['structure_kept'] = {k: so[k] == sn[k] == sa[k] for k in so}
    before, after = set(xref_targets(o_body)), set(xref_targets(acc))
    rep['broken_xrefs_new'] = sorted(after - before); rep['broken_xrefs_preexisting'] = sorted(before & after)
    mine = [x for x in n_root.find(q('body')).iter(q('ins'), q('del')) if own(x, author, min_id)]
    mids = [x.get(q('id')) for x in mine]
    others = {x.get(q('id')) for x in n_root.iter() if x.get(q('id')) is not None} - set(mids)
    rep['own_changes'] = len(mine)
    rep['revision_ids_unique'] = len(mids) == len(set(mids)) and not (set(mids) & others)
    rep['own_changes_dated'] = all(x.get(q('date')) for x in mine)
    rep['ok'] = bool(rep['reject_equals_original'] and rep.get('accept_equals_expected', True)
                     and all(rep['structure_kept'].values()) and not rep['broken_xrefs_new']
                     and rep['revision_ids_unique'] and rep['own_changes_dated'] and rep['own_changes'])
    return rep

def dump(path, grep):
    root = load(path); body = root.find(q('body')); infield = field_runs(body)
    for i, p in enumerate(body.iter(q('p'))):
        _, items = model(p, infield); out, prev = [], None
        for kind, x, *_ in items:
            if kind == 'text':
                out.append(run_text(x)); prev = None
            elif kind == 'bar':
                tags = {c.tag.split('}')[1] for c in x.iter()}
                lab = ('Field' if x in infield else {'hyperlink': 'Link', 'ins': 'Insertion', 'del': 'Deletion',
                       'fldSimple': 'Field', 'sdt': 'Control', 'oMath': 'Equation'}.get(
                    x.tag.split('}')[1]) or next((v for k, v in (('commentReference', 'Comment'), ('footnoteReference',
                    'Footnote'), ('endnoteReference', 'Endnote'), ('drawing', 'Image'), ('pict', 'Image'), ('tab', 'Tab'),
                    ('br', 'Break')) if k in tags), x.tag.split('}')[1]))
                txt = vis(x) if x.tag != q('del') else ''.join(t.text or '' for t in x.iter(q('delText')))
                if prev == lab == 'Field' and out:
                    out[-1] = out[-1][:-1] + txt + RB
                else:
                    out.append(LB + '%s:%s' % (lab, txt) + RB); prev = lab
        line = ''.join(out)
        if grep and norm(grep).lower() not in norm(line).lower():
            continue
        st = p.find('%s/%s' % (q('pPr'), q('pStyle')))
        print('P%d%s\t%s' % (i, ' [%s]' % st.get(q('val')) if st is not None else '', line))

def info(path):
    """Names already used in the file: candidates for the author question."""
    CP = '{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}'
    DC = '{http://purl.org/dc/elements/1.1/}'
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        core = etree.fromstring(z.read('docProps/core.xml')) if 'docProps/core.xml' in names else None
        com = etree.fromstring(z.read('word/comments.xml')) if 'word/comments.xml' in names else None
    body = load(path).find(q('body'))
    get = lambda tag: core.find(tag).text if core is not None and core.find(tag) is not None else None
    revs = Counter(x.get(q('author')) for x in body.iter(q('ins'), q('del')) if x.get(q('author')))
    coms = Counter(c.get(q('author')) for c in com.iter(q('comment'))) if com is not None else Counter()
    generic = {'gastbenutzer', 'gast', 'benutzer', 'user', 'guest', 'author', 'autor', 'admin', 'administrator',
               'uni', 'unknown', 'anonymous', 'python-docx', 'microsoft office user', 'microsoft office-benutzer',
               'windows user', 'windows-benutzer', 'claude'}
    seen = Counter()
    for name, n in list(coms.items()) + list(revs.items()) + [(get(CP + 'lastModifiedBy'), 1), (get(DC + 'creator'), 1)]:
        if name and name.strip().lower() not in generic and not name.lower().startswith('claude'):
            seen[name.strip()] += n
    print(json.dumps({'lastModifiedBy': get(CP + 'lastModifiedBy'), 'creator': get(DC + 'creator'),
                      'revision_authors': dict(revs.most_common()), 'comment_authors': dict(coms.most_common()),
                      'personal_name_candidates': [k for k, _ in seen.most_common()]}, ensure_ascii=False, indent=1))

def textcheck(g):
    """Compare text exports (pandoc --track-changes, or Word via PowerShell) with expected/original."""
    n = lambda s: re.sub(r'\s+', ' ', re.sub(r'[\x00-\x08\x0b-\x1f]', ' ', s).translate(NORM)).strip()
    rd = lambda f: open(f, encoding='utf-8-sig').read()
    rep, raw = {}, ''
    if g.accepted:
        raw = rd(g.accepted); acc = n(re.sub(r'\[\d+\]', '', raw))     # pandoc renders footnote marks as [n]
        exp = json.load(open(g.expected, encoding='utf-8'))
        if g.report:                                  # only paragraphs this round changed or added
            exp = [exp[k] for k in json.load(open(g.report, encoding='utf-8'))['changed_paragraphs']]
        exp = [t for t in exp if t and t.strip()]
        miss = [t for t in exp if n(t) not in acc]
        rep['accepted_has_all_expected'] = not miss; rep['missing'] = miss[:10]
    if g.rejected and g.rejected_base:
        rep['rejected_equals_base'] = n(rd(g.rejected)) == n(rd(g.rejected_base))
    errs = lambda txt: Counter(re.findall(r'(?:Fehler!|Error!|Error:) [^\n.]{3,60}', txt))
    found = errs(raw + ''.join('\n' + rd(f) for f in g.scan or []))
    known = errs(''.join('\n' + rd(f) for f in g.scan_base or []))
    rep['field_errors_new'] = dict(found - known); rep['field_errors_preexisting'] = dict(found & known)
    rep['ok'] = all(v for k, v in rep.items() if k in ('accepted_has_all_expected', 'rejected_equals_base')) \
        and not rep['field_errors_new']
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return 0 if rep['ok'] else 1

def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    d = sp.add_parser('dump'); d.add_argument('docx'); d.add_argument('--grep')
    sp.add_parser('info').add_argument('docx')
    a = sp.add_parser('apply'); a.add_argument('docx'); a.add_argument('ops'); a.add_argument('out')
    a.add_argument('--author', required=True); a.add_argument('--date')
    c = sp.add_parser('check'); c.add_argument('orig'); c.add_argument('out')
    c.add_argument('--author', required=True); c.add_argument('--min-id', type=int, default=0)
    c.add_argument('--max-id', type=int, help='with a shared author label: last id from OUT.report.json')
    c.add_argument('--expected', help='OUT.expected.json written by apply')
    t = sp.add_parser('textcheck'); t.add_argument('--accepted'); t.add_argument('--expected')
    t.add_argument('--report', help='OUT.docx.report.json: check only changed paragraphs')
    t.add_argument('--rejected'); t.add_argument('--rejected-base'); t.add_argument('--scan', nargs='*')
    t.add_argument('--scan-base', nargs='*', help='same export of the original: its errors are pre-existing')
    g = ap.parse_args()
    if g.cmd == 'textcheck':
        return textcheck(g)
    if g.cmd == 'dump':
        return dump(g.docx, g.grep)
    if g.cmd == 'info':
        return info(g.docx)
    if g.cmd == 'apply':
        if same_file(g.docx, g.out):
            print('error: OUT is the input file (%s). Write to a copy and replace the original only after '
                  'the checks.' % g.out, file=sys.stderr)
            return 3
        date = g.date or datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        spec = json.load(open(g.ops, encoding='utf-8'))
        doc = Doc(g.docx, g.author, date); res = doc.apply(spec['ops'] if isinstance(spec, dict) else spec)
        save(g.docx, doc.root, g.out)
        json.dump(doc.expected, open(g.out + '.expected.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        rep = {'author': g.author, 'date': date, 'first_id': doc.first_id, 'last_id': doc.last_id,
               'changed_paragraphs': [k for k, c in enumerate(doc.changed) if c], 'results': res,
               'applied': sum(r['status'] == 'applied' for r in res), 'refused': sum(r['status'] == 'refused' for r in res)}
        json.dump(rep, open(g.out + '.report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(json.dumps({k: rep[k] for k in ('applied', 'refused', 'first_id', 'last_id')}),
              *[json.dumps(r, ensure_ascii=False) for r in res if r['status'] == 'refused'], sep='\n')
        return 2 if rep['refused'] else 0
    global MAXID
    MAXID = g.max_id
    exp = json.load(open(g.expected, encoding='utf-8')) if g.expected else None
    rep = check(g.orig, g.out, g.author, g.min_id, exp)
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return 0 if rep['ok'] else 1

if __name__ == '__main__':
    sys.exit(main())
