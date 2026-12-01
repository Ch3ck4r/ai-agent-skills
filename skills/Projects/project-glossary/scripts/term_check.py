#!/usr/bin/env python3
"""Report glossary variants that are still present in documents.

usage: python3 term_check.py CHECKLIST.csv PATH [PATH ...]

CHECKLIST.csv columns: variant, canonical, kind, note (note may be missing)
  kind "word":  the variant must not occur; any hit makes the exit code 1
  kind "sense": the variant is legitimate in another sense (often it is
                itself a defined term); every hit is listed for review
  an empty kind counts as "word"
A variant starting with "re:" is a regular expression. Otherwise matching
ignores case, treats spaces and hyphens alike, and allows common English
and German endings. Reads text files and the text of .docx, .pptx and
.xlsx; tracked deletions and text moved away in .docx are skipped. Folders
are searched for these file types; the report counts the other files in
them (outside .git) as outside the check.

The report ends with the files checked, skipped and missing.
Exit codes:
  0  at least one file checked and no "word" hit
  1  "word" hits remain
  2  invalid call, nothing to rely on: the check list cannot be read, lacks
     a column, has no rules, an unknown kind or a bad regular expression;
     or a path does not exist, a file named directly has an unreadable type,
     a file could not be read, or no file was left to check
Needs only the Python 3 standard library.
"""
import csv
import html
import re
import sys
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path

TEXT = {".md", ".txt", ".csv", ".tsv", ".json", ".yaml", ".yml", ".toml", ".py",
        ".js", ".ts", ".html", ".htm", ".svg", ".xml", ".mmd", ".tex", ".rst",
        ".prompt", ".j2", ".jinja"}
PARTS = {".docx": r"word/(document|header\d*|footer\d*|footnotes|endnotes|comments)\.xml",
         ".pptx": r"ppt/(slides/slide|notesSlides/notesSlide)\d+\.xml",
         ".xlsx": r"xl/(sharedStrings|worksheets/sheet\d+)\.xml"}
ENDINGS = r"(?:s|es|e|en|n|er|ern|ed|ing)?"
GAP = r"[\s\-‐‑]?"
COLUMNS = ("variant", "canonical", "kind")
KINDS = ("word", "sense")


def compile_variant(variant):
    if variant.startswith("re:"):
        return re.compile(variant[3:], re.I)
    words = [re.escape(w) for w in re.split(r"[\s\-‐‑]+", variant.strip()) if w]
    return re.compile(r"(?<!\w)" + GAP.join(words) + ENDINGS + r"(?!\w)", re.I)


def load_checks(path):
    """Rules from the check list, or a list of problems that make it unusable."""
    problems, checks = [], []
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            fields = [(n or "").strip().lower() for n in (reader.fieldnames or [])]
            missing = [c for c in COLUMNS if c not in fields]
            if missing:
                return [], ["check list %s: column(s) missing: %s (found: %s)"
                            % (path, ", ".join(missing), ", ".join(fields) or "none")]
            reader.fieldnames = fields
            for line, row in enumerate(reader, 2):
                variant = (row.get("variant") or "").strip()
                if not variant:
                    continue
                kind = (row.get("kind") or "word").strip().lower() or "word"
                if kind not in KINDS:
                    problems.append("check list line %d: unknown kind %r for %r (allowed: word, sense)"
                                    % (line, kind, variant))
                    continue
                try:
                    rx = compile_variant(variant)
                except re.error as error:
                    problems.append("check list line %d: bad regular expression %r (%s)" % (line, variant, error))
                    continue
                checks.append((variant, (row.get("canonical") or "").strip(), kind,
                               (row.get("note") or "").strip(), rx))
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        return [], ["check list %s cannot be read: %s" % (path, error)]
    if not checks and not problems:
        problems.append("check list %s has no rules (no row with a variant)" % path)
    return checks, problems


def units(path):
    """Yield (location, text) for each line, paragraph, cell or string."""
    ext = path.suffix.lower()
    if ext in TEXT:
        text = path.read_text(encoding="utf-8", errors="replace")
        for n, line in enumerate(text.splitlines(), 1):
            yield f"line {n}", line
    elif ext in PARTS:
        with zipfile.ZipFile(path) as z:
            names = sorted(n for n in z.namelist() if re.fullmatch(PARTS[ext], n))
            for name in names:
                xml = z.read(name).decode("utf-8", "replace")
                # Drop tracked deletions and moved-away text. A self-closing <w:del/> or
                # <w:moveFrom/> only marks a paragraph mark and must not open a match.
                xml = re.sub(r"<w:(del|moveFrom)(?:\s[^>]*)?(?<!/)>.*?</w:\1>", "", xml, flags=re.S)
                for i, chunk in enumerate(re.split(r"</w:p>|</a:p>|</si>|</c>", xml), 1):
                    found = re.findall(r"<(?:w:|a:)?t(?:\s[^>]*)?>([^<]*)<", chunk)
                    text = html.unescape("".join(found))
                    if text.strip():
                        yield f"{name} #{i}", text


def targets(paths, checklist):
    """Files to check, paths that are missing or named directly with a type that cannot be read,
    and the count of other file types found in the named folders."""
    files, missing, unreadable, others = [], [], [], Counter()
    readable = TEXT | PARTS.keys()
    for p in map(Path, paths):
        if p.is_dir():
            for f in sorted(p.rglob("*")):
                if not f.is_file():
                    continue
                if f.suffix.lower() in readable:
                    files.append(f)
                elif ".git" not in f.relative_to(p).parts:
                    others[f.suffix.lower() or "(no extension)"] += 1
        elif p.is_file():
            if p.suffix.lower() in readable:
                files.append(p)
            else:
                unreadable.append("%s (type %s cannot be read; export it to .md or .txt first)"
                                  % (p, p.suffix or "without extension"))
        else:
            missing.append(str(p))
    seen, unique = set(), []
    for f in files:
        key = f.resolve()
        if key != checklist and key not in seen:
            seen.add(key)
            unique.append(f)
    return unique, missing, unreadable, others


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    checks, problems = load_checks(argv[1])
    if problems:
        print("INVALID CHECK LIST, nothing was checked:")
        for p in problems:
            print("  " + p)
        return 2
    files, missing, unreadable, others = targets(argv[2:], Path(argv[1]).resolve())
    counts, checked = {}, 0
    for path in files:
        try:
            for loc, text in units(path):
                text = unicodedata.normalize("NFC", text)
                for variant, canonical, kind, note, rx in checks:
                    for m in rx.finditer(text):
                        a, b = max(m.start() - 45, 0), min(m.end() + 45, len(text))
                        hint = f" ({note})" if note else ""
                        print(f"{kind.upper():5} {m.group(0)!r} -> {canonical}{hint} | "
                              f"{path} {loc} | ...{text[a:b].strip()}...")
                        counts[(kind, variant)] = counts.get((kind, variant), 0) + 1
            checked += 1
        except (OSError, zipfile.BadZipFile, KeyError) as error:
            unreadable.append("%s (could not be read: %s)" % (path, error))
    words = sum(n for (k, _), n in counts.items() if k == "word")
    senses = sum(n for (k, _), n in counts.items() if k != "word")
    print(f"\n{words} word hit(s), {senses} sense hit(s) for review")
    for (kind, variant), n in sorted(counts.items(), key=lambda x: (x[0][0] != "word", -x[1])):
        print(f"  {kind:5} {variant}: {n}")
    print(f"\nchecked: {checked} file(s) with {len(checks)} rule(s)")
    if others:
        kinds = ", ".join(f"{ext} {n}" for ext, n in sorted(others.items(), key=lambda x: (-x[1], x[0])))
        print(f"outside the check: {sum(others.values())} file(s) of other types in the named folders ({kinds})")
    for label, items in (("missing", missing), ("skipped", unreadable)):
        if items:
            print(f"{label}: {len(items)}")
            for item in items:
                print("  " + item)
    if missing or unreadable or not checked:
        reason = "no file was checked" if not checked else "not every named path was checked"
        print(f"INVALID CALL: {reason}; the result above is incomplete (exit 2)")
        return 2
    return 1 if words else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
