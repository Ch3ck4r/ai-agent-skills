#!/usr/bin/env python3
"""handover.py - guarded update of a Markdown handover file.

The head line is '> Updated: YYYY-MM-DD · Revision: X · Base revision: Y · Editor: E — summary'
or its German form '> Stand: TT.MM.JJJJ · Revision: X · Basisrevision: Y · Bearbeitung: E — ...'.
Both are read; a new head line, an archive header and the archive link keep the language of
the existing head line.

  check   FILE --base REV
          exit 1 if the head revision is no longer REV (someone else wrote)
  write   FILE --base REV --new REV --editor "Claude (platform)" --summary "one sentence" --entry ENTRY.md
          [--after "Section title"] [--date DATE]
          new head line, ENTRY.md inserted before the first '## ' section (or after the named one)
  archive FILE --base REV --new REV --editor E --summary S --to ARCHIVE.md (--keep N [--pin TEXT ...] | --move TEXT ...)
          moves whole '## ' sections verbatim into ARCHIVE.md (newest first), links it in the head,
          writes the archive first and the main file only after the archive was read back.
          A repeated run after an interruption adds no section to the archive twice.
All writes keep BOM and line endings and read the result back. write and archive hold FILE.lock
while they run (exit 1 if another run holds it), check the head revision again right before each
write, and replace each file in one step through a temporary file.
"""
import argparse, datetime, os, re, sys, tempfile
from pathlib import Path
from urllib.parse import quote

HEAD = re.compile(r'^> (Stand|Updated): .*?Revision: ([\w.]+).*$', re.M)
BOM = b'\xef\xbb\xbf'
WORDS = {
    'de': {'head': 'Stand', 'base': 'Basisrevision', 'editor': 'Bearbeitung', 'date': '%d.%m.%Y',
           'archive': '# Archiv: %s\n\n> Wörtlich ausgelagerte ältere Einträge aus [%s](%s), neueste zuerst.\n\n',
           'older': '> Ältere Einträge: [%s](%s)'},
    'en': {'head': 'Updated', 'base': 'Base revision', 'editor': 'Editor', 'date': '%Y-%m-%d',
           'archive': '# Archive: %s\n\n> Older entries moved here verbatim from [%s](%s), newest first.\n\n',
           'older': '> Older entries: [%s](%s)'},
}

def current(text):
    m = HEAD.search(text[:6000])
    return m.group(2) if m else None

def language(text):
    """'de' for a German head line ('> Stand: ...'), otherwise 'en'."""
    m = HEAD.search(text[:6000])
    return 'de' if m and m.group(1) == 'Stand' else 'en'

def read(path):
    raw = Path(path).read_bytes()
    return raw.decode('utf-8-sig').replace('\r\n', '\n'), raw.startswith(BOM), '\r\n' if b'\r\n' in raw else '\n'

def file_mode(target):
    """Permissions for the replacement: those of the existing file, else the usual default."""
    try:
        return os.stat(target).st_mode & 0o7777
    except FileNotFoundError:
        mask = os.umask(0)
        os.umask(mask)
        return 0o666 & ~mask

def save(path, text, bom, nl):
    data = (BOM if bom else b'') + text.replace('\n', nl).encode('utf-8')
    target = Path(path)
    fd, tmp = tempfile.mkstemp(prefix='.' + target.name + '.', suffix='.tmp', dir=str(target.parent.resolve()))
    try:
        with os.fdopen(fd, 'wb') as fh:
            fh.write(data)
        os.chmod(tmp, file_mode(target))
        os.replace(tmp, target)
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass
    return read(path)[0]

LOCK_FORMAT = b'project-handover lock v2\n'

def acquire(path):
    """Keep the same sidecar across runs. Its open handle holds the OS lock."""
    lock = Path(str(path) + '.lock')
    try:
        # Exclusive creation also keeps earlier versions from starting a writer.
        with lock.open('xb') as new:
            new.write(LOCK_FORMAT)
    except FileExistsError:
        pass
    handle = lock.open('r+b')
    try:
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except (BlockingIOError, PermissionError):
        handle.close()
        print(f'STOP: another writer holds {lock.name} or the filesystem refused the lock.')
        return None
    except BaseException:
        handle.close()
        raise
    if handle.read() != LOCK_FORMAT:
        handle.close()
        print(f'STOP: {lock.name} belongs to an earlier run. After confirming that all writers '
              'are stopped, move that old sidecar aside and run again with the current helper.')
        return None
    return handle

def unchanged(path, base):
    """Conditional write: the head must still carry the base revision right before writing."""
    rev = current(read(path)[0])
    if rev != base:
        print('STOP: head revision changed to %s during this run (base %s). Nothing more written; '
              're-read and merge.' % (rev, base))
        return False
    return True

def sections(text):
    """Head (up to the first '## ') and the list of '## ' sections; head + ''.join(sections) == text."""
    k = text.find('\n## ')
    if k < 0:
        return text, []
    head, rest = text[:k + 1], text[k + 1:]
    secs = [p for p in re.split(r'(?m)^(?=## )', rest) if p]
    assert head + ''.join(secs) == text
    return head, secs

def title(sec):
    return sec.splitlines()[0][3:].strip()

def headline(a, lang):
    dot, dash, w = chr(0xB7), chr(0x2014), WORDS[lang]
    date = a.date or datetime.date.today().strftime(w['date'])
    return ('> %s: %s ' + dot + ' Revision: %s ' + dot + ' %s: %s ' + dot + ' %s: %s ' + dash + ' %s') % (
        w['head'], date, a.new, w['base'], a.base, w['editor'], a.editor, a.summary)

def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    for name in ('check', 'write', 'archive'):
        p = sp.add_parser(name); p.add_argument('file'); p.add_argument('--base', required=True)
        if name != 'check':
            for opt in ('--new', '--editor', '--summary'):
                p.add_argument(opt, required=True)
            p.add_argument('--date')
    w = sp.choices['write']; w.add_argument('--entry', required=True); w.add_argument('--after')
    r = sp.choices['archive']; r.add_argument('--to', required=True); r.add_argument('--keep', type=int)
    r.add_argument('--pin', nargs='*', default=[]); r.add_argument('--move', nargs='*')
    a = ap.parse_args()
    if a.cmd == 'check':
        rev = current(read(a.file)[0])
        if rev != a.base:
            print('STOP: head revision is %s, base was %s. Re-read, merge, then write.' % (rev, a.base))
            return 1
        print('ok: head revision is still %s' % rev); return 0
    try:
        lock = acquire(a.file)
        if lock is None:
            return 1
        with lock:
            return update(a)
    except OSError as exc:
        print(f'STOP: {exc}. Check access to the named file, then re-read the base revision and retry.', file=sys.stderr)
        return 2

def update(a):
    text, bom, nl = read(a.file)
    rev = current(text)
    if rev != a.base:
        print('STOP: head revision is %s, base was %s. Re-read, merge, then write.' % (rev, a.base))
        return 1
    lang = language(text)
    line = headline(a, lang)
    if a.cmd == 'write':
        text = HEAD.sub(lambda m: line, text, count=1)
        entry = read(a.entry)[0].strip('\n') + '\n'
        head, secs = sections(text)
        at = 0
        if a.after:
            at = next((i + 1 for i, s in enumerate(secs) if title(s).startswith(a.after)), None)
            if at is None:
                print('ERROR: no section starting with "%s"' % a.after); return 2
        if not secs:
            text = text.rstrip('\n') + '\n\n' + entry
        else:
            before = head.rstrip('\n') + '\n\n' if at == 0 else head + ''.join(secs[:at])
            if at and not before.endswith('\n\n'):
                before = before.rstrip('\n') + '\n\n'
            text = before + entry + '\n' + ''.join(secs[at:])
        if not unchanged(a.file, a.base):
            return 1
        back = save(a.file, text, bom, nl)
        if current(back) != a.new or entry.strip('\n') not in back:
            print('ERROR: read-back failed'); return 2
        print('written: revision %s (base %s), entry "%s"' % (a.new, a.base, entry.splitlines()[0][:80]))
        return 0
    # archive
    head, secs = sections(text)
    if a.move:
        pick = [i for i, s in enumerate(secs) if any(title(s).startswith(m) for m in a.move)]
    elif a.keep is not None:
        pick = [i for i in range(a.keep, len(secs)) if not any(p in title(secs[i]) for p in a.pin)]
    else:
        print('ERROR: give --keep N or --move TITLE ...'); return 2
    if not pick:
        print('nothing to move'); return 0
    moving = [secs[i] if secs[i].endswith('\n') else secs[i] + '\n' for i in pick]
    kept = [s for i, s in enumerate(secs) if i not in set(pick)]
    arch = Path(a.to); main_path = Path(a.file)
    if arch.resolve() == main_path.resolve() or (arch.exists() and main_path.samefile(arch)):
        print('STOP: choose an archive file distinct from the main handover.'); return 2
    link = quote(os.path.relpath(arch, main_path.parent).replace(os.sep, '/'))
    if arch.exists():
        atext, abom, anl = read(arch); ahead, asecs = sections(atext)
        if not asecs:
            ahead = atext.rstrip('\n') + '\n\n'
    else:
        abom, anl, asecs = bom, nl, []
        back_link = quote(os.path.relpath(main_path, arch.parent).replace(os.sep, '/'))
        ahead = WORDS[lang]['archive'] % (main_path.stem, main_path.name, back_link)
    present = {s.rstrip('\n') for s in asecs}
    adding = [s for s in moving if s.rstrip('\n') not in present]
    if len(adding) < len(moving):
        print('note: %d of %d section(s) already in %s (repeated run); not added again' % (
            len(moving) - len(adding), len(moving), arch.name))
    if adding:
        if not unchanged(a.file, a.base):
            return 1
        aback = save(arch, ahead + ''.join(adding) + ''.join(asecs), abom, anl)
    else:
        aback = read(arch)[0]
    got = [s.rstrip('\n') for s in sections(aback)[1]]
    if any(got.count(s.rstrip('\n')) != 1 for s in moving):
        print('ERROR: archive read-back failed; main file untouched'); return 2
    head = HEAD.sub(lambda m: line, head, count=1)
    if arch.name not in head:
        m = HEAD.search(head)
        head = head[:m.end()] + '\n' + WORDS[lang]['older'] % (arch.name, link) + head[m.end():]
    if not unchanged(a.file, a.base):
        return 1
    back = save(a.file, head + ''.join(kept), bom, nl)
    ok = current(back) == a.new and all(s.rstrip('\n') not in back for s in moving) and \
        all(s.rstrip('\n') in back for s in kept)
    if not ok:
        print('ERROR: main read-back failed (archive already written: %s)' % arch); return 2
    print('archived %d section(s) to %s, kept %d; revision %s (base %s); main %d -> %d bytes' % (
        len(moving), arch.name, len(kept), a.new, a.base, len(text.encode()), len(back.encode())))
    return 0

if __name__ == '__main__':
    sys.exit(main())
