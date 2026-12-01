#!/usr/bin/env python3
"""corpus.py - page-text corpus for checking claims against sources. Needs pypdf.

  build OUT_DIR FILE...            one OUT_DIR/<id>.pages.txt per PDF or .txt, plus index.json
  list  OUT_DIR                    ids, pages, printed-page offset, first line
  find  OUT_DIR TEXT [--ctx N]     tolerant search (hyphenation, ligatures, quotes, case)
  page  OUT_DIR ID N               text of PDF page N (1-based)
  grep  OUT_DIR ID|all REGEX [--ctx N]

Page labels: "p. X (PDF p. Y)" when a printed page number was detected consistently,
otherwise "PDF p. Y". Direct quotes need the printed page: confirm it on the page image.

Ids come from the file name. A file whose name is already taken by another file (same
name in another folder, names differing only in case, paper.pdf next to paper.txt,
or the same first 60 characters)
gets the name plus a short hash of its path, e.g. paper__3f2a1c; build reports it.
Rebuilding the same file keeps its id.
"""
import argparse, hashlib, json, os, re, sys, unicodedata
from collections import Counter
from pathlib import Path

QUOTES = str.maketrans({chr(0x2019): "'", chr(0x2018): "'", chr(0x201C): '"', chr(0x201D): '"', chr(0x201E): '"',
                        chr(0xAB): '"', chr(0xBB): '"', chr(0x2013): '-', chr(0x2014): '-', chr(0xAD): ''})

def norm(s, dehyphen=True):
    s = unicodedata.normalize('NFKC', s).translate(QUOTES)
    if dehyphen:
        s = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', s)
    return re.sub(r'\s+', ' ', s).strip().lower()

def slug(path):
    return re.sub(r'[^A-Za-z0-9._-]+', '_', Path(path).stem)[:60]

def real(path):
    return os.path.realpath(path)

def read_index(out):
    """Reject ambiguous legacy page files before any reader or builder uses them."""
    out = Path(out)
    idx = json.loads((out / 'index.json').read_text(encoding='utf-8'))
    seen = {}
    for doc in idx:
        key = doc.casefold()
        for first in seen.get(key, ()):
            a, b = (out / (name + '.pages.txt') for name in (first, doc))
            if not a.is_file() or not b.is_file() or a.samefile(b):
                raise SystemExit(f'error: legacy corpus IDs {first!r} and {doc!r} have ambiguous page files. '
                                 'Build a fresh output directory from every original source listed in index.json '
                                 'and update the citation-to-ID mapping.')
        seen.setdefault(key, []).append(doc)
    return idx

def assign_id(fpath, idx, occupied=None):
    """Id for fpath: its existing id, else the slug, else slug plus a short hash of the path."""
    rp = real(fpath)
    for d, e in idx.items():
        previous = e.get('path') or real(e['file'])
        try:
            matches = os.path.samefile(previous, rp)
        except FileNotFoundError:
            matches = previous == rp
        if matches:
            return d, None
    base = slug(fpath)
    if occupied is None:
        occupied = {name.casefold(): name for name in idx}
    if base.casefold() not in occupied:
        return base, None
    h = hashlib.sha1(rp.encode('utf-8')).hexdigest()
    for n in (6, 10, 40):
        cand = '%s__%s' % (base, h[:n])
        if cand.casefold() not in occupied:
            return cand, occupied[base.casefold()]
    raise SystemExit('error: no free id for %s' % fpath)

def pages_of(path):
    if path.lower().endswith('.pdf'):
        from pypdf import PdfReader
        return [(pg.extract_text() or '') for pg in PdfReader(path).pages]
    txt = Path(path).read_text(encoding='utf-8', errors='replace')
    parts = re.split(r'^=== PDF p\. \d+ ===$', txt, flags=re.M)
    return [p.strip('\n') for p in parts[1:]] if len(parts) > 1 else txt.split('\f')

def printed_offset(pages):
    offs = []
    for i, t in enumerate(pages, 1):
        lines = [l.strip() for l in t.splitlines() if l.strip()]
        for l in lines[:2] + lines[-2:]:
            m = re.fullmatch(r'(?:page\s+|seite\s+|s\.\s*)?(\d{1,4})', l, re.I) or \
                re.match(r'(\d{1,4})\s{2,}\S', l) or re.search(r'\S\s{2,}(\d{1,4})$', l)
            if m:
                offs.append(int(m.group(1)) - i); break
    if len(offs) >= 3:
        off, n = Counter(offs).most_common(1)[0]
        if n >= max(3, 0.4 * len(pages)):
            return off
    return None

def label(idx, doc, n):
    off = idx[doc].get('offset')
    return 'p. %d (PDF p. %d)' % (n + off, n) if off is not None else 'PDF p. %d' % n

def load(out):
    idx = read_index(out)
    pages = {d: pages_of(str(Path(out) / (d + '.pages.txt'))) for d in idx}
    return idx, pages

def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    b = sp.add_parser('build'); b.add_argument('out'); b.add_argument('files', nargs='+')
    sp.add_parser('list').add_argument('out')
    f = sp.add_parser('find'); f.add_argument('out'); f.add_argument('text'); f.add_argument('--ctx', type=int, default=200)
    p = sp.add_parser('page'); p.add_argument('out'); p.add_argument('id'); p.add_argument('n', type=int)
    g = sp.add_parser('grep'); g.add_argument('out'); g.add_argument('id'); g.add_argument('regex')
    g.add_argument('--ctx', type=int, default=150)
    a = ap.parse_args()
    if a.cmd == 'build':
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
        idx = read_index(out) if (out / 'index.json').exists() else {}
        occupied = {name.casefold(): name for name in idx}
        for existing in out.iterdir():
            if existing.name.lower().endswith('.pages.txt'):
                name = existing.name[:-len('.pages.txt')]
                occupied.setdefault(name.casefold(), name)
        for fpath in a.files:
            d, clash = assign_id(fpath, idx, occupied); pg = pages_of(fpath)
            if clash:
                print('note: id %r is in use; %s gets id %r' % (clash, fpath, d))
            (out / (d + '.pages.txt')).write_text(''.join('=== PDF p. %d ===\n%s\n' % (i, t) for i, t in enumerate(pg, 1)),
                                                 encoding='utf-8')
            empty = sum(1 for t in pg if len(t.strip()) < 50)
            idx[d] = {'file': str(fpath), 'path': real(fpath), 'pages': len(pg), 'offset': printed_offset(pg),
                      'near_empty_pages': empty}
            occupied[d.casefold()] = d
            print('%-40s %3d pages  offset=%s  near-empty=%d%s' % (d, len(pg), idx[d]['offset'], empty,
                  '  <- scanned? needs OCR' if empty > len(pg) / 2 else ''))
        (out / 'index.json').write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding='utf-8')
        return 0
    idx, pages = load(a.out)
    if a.cmd == 'list':
        for d, v in idx.items():
            first = next((l.strip() for l in pages[d][0].splitlines() if l.strip()), '') if pages[d] else ''
            print('%-40s %3d pages offset=%s  %s' % (d, v['pages'], v['offset'], first[:70]))
    elif a.cmd == 'find':
        n_hits = 0
        for d, pg in pages.items():
            for i, t in enumerate(pg, 1):
                for variant in (True, False):
                    nt, nq = norm(t, variant), norm(a.text, variant)
                    k = nt.find(nq)
                    if k >= 0:
                        n_hits += 1
                        print('%s %s: ...%s...' % (d, label(idx, d, i), nt[max(0, k - a.ctx):k + len(nq) + a.ctx])); break
        print('%d hit(s)' % n_hits)
    elif a.cmd == 'page':
        print('[%s %s]' % (a.id, label(idx, a.id, a.n))); print(pages[a.id][a.n - 1])
    elif a.cmd == 'grep':
        rx = re.compile(a.regex, re.I)
        for d in (pages if a.id == 'all' else [a.id]):
            for i, t in enumerate(pages[d], 1):
                flat = re.sub(r'\s+', ' ', t)
                for m in rx.finditer(flat):
                    print('%s %s: ...%s...' % (d, label(idx, d, i), flat[max(0, m.start() - a.ctx):m.end() + a.ctx]))
    return 0

if __name__ == '__main__':
    sys.exit(main())
