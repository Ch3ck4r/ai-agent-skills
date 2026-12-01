#!/usr/bin/env python3
"""Deterministic project inventory for the build-project-map skill.

Produces PROJECT_INVENTORY.csv (the machine-readable state of a project) and
the exact folder hierarchy used in PROJECT_MAP.md.

Two kinds of column live in the CSV, and the distinction matters:

  machine columns   path, kind, area, size_bytes, modified, sha256
                    Derived mechanically. Paths are normalized to Unicode NFC
                    so a project hashes identically on macOS, Linux, and
                    Windows. Reproducible on any machine.

  judgement columns family, notes
                    Written by a person or a model. Never derived here.

The inventory hash covers ONLY path and content hash. That is deliberate:
adding a semantic label to a row must not make the map look stale, and
touching a file without changing its content is not drift. The hash answers
exactly one question — has the file set changed? — and nothing else.

Usage
-----
    python inventory.py build --root . --root-label my-project
    python inventory.py check --root .
    python inventory.py hash --inventory PROJECT_INVENTORY.csv

Without --out, --tree-out or --inventory, build and check use PROJECT_INVENTORY.csv and
PROJECT_HIERARCHY.txt in the project root given by --root, whatever the working directory.
Exit codes for `check`: 0 = unchanged, 1 = drift detected, 2 = error.
"""

from __future__ import annotations

import argparse
import csv
import fnmatch
import hashlib
import io
import os
import signal
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_VERSION = "2"

MACHINE_FIELDS = ["path", "kind", "area", "size_bytes", "modified", "sha256"]
JUDGEMENT_FIELDS = ["family", "notes"]
FIELDS = MACHINE_FIELDS + JUDGEMENT_FIELDS

# Conservative defaults. Anything genuinely part of a project survives these;
# anything matched here is noise that would distort artifact counts.
DEFAULT_EXCLUDES = [
    ".git", ".svn", ".hg",
    "node_modules", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    ".venv", "venv", "env",
    ".idea", ".vscode", ".vs",
    ".DS_Store", "Thumbs.db", "desktop.ini",
    "*.pyc", "*.pyo", "*.tmp", "*.temp", "*.swp", "*.lock",
    "~$*",          # Word/Excel lock files
    ".~lock.*",     # LibreOffice lock files
    ".Trash-*", "$RECYCLE.BIN",
]

# The skill's own outputs never count as source artifacts.
SELF_OUTPUTS = [
    "PROJECT_MAP.md",
    "PROJECT_INVENTORY.csv",
    "PROJECT_INVENTORY.json",
    "PROJECT_HIERARCHY.txt",  # scratch tree, pasted into the map then deleted
]


def is_excluded(name: str, rel_path: str, patterns: list[str]) -> bool:
    """Match against the basename and against the root-relative path."""
    for pat in patterns:
        if fnmatch.fnmatch(name, pat) or fnmatch.fnmatch(rel_path, pat):
            return True
        if rel_path == pat or rel_path.startswith(pat.rstrip("/") + "/"):
            return True
    return False


def npath(path: str) -> str:
    """Normalize a path to Unicode NFC.

    macOS hands back filenames decomposed (NFD); Linux and Windows use
    composed form (NFC). Without this, the same project produces a different
    inventory hash depending on which machine built it — an "Übung" folder is
    literally a different string on a Mac. Every path entering a row, a hash,
    or a comparison goes through here.
    """
    return unicodedata.normalize("NFC", path)


def area_of(rel_path: str, depth: int) -> str:
    """Grouping key: the first `depth` path segments, excluding the filename."""
    parts = rel_path.split("/")[:-1]
    if not parts:
        return "(root)"
    return "/".join(parts[:depth])


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def walk(root: Path, patterns: list[str], hash_files: bool, area_depth: int):
    """Return (file rows, folder paths). Excluded folders are never descended into."""
    rows: list[dict] = []
    folders: list[str] = []

    for dirpath, dirnames, filenames in os.walk(root):
        current = Path(dirpath)
        rel_dir = npath(current.relative_to(root).as_posix())
        rel_dir = "" if rel_dir == "." else rel_dir

        kept = []
        for d in sorted(dirnames):
            d = npath(d)
            rel_child = f"{rel_dir}/{d}" if rel_dir else d
            if is_excluded(d, rel_child, patterns):
                continue
            kept.append(d)
            folders.append(rel_child)
        dirnames[:] = kept

        for f in sorted(filenames):
            f = npath(f)
            rel_file = f"{rel_dir}/{f}" if rel_dir else f
            if is_excluded(f, rel_file, patterns):
                continue
            full = current / f
            try:
                stat = full.stat()
            except OSError as exc:
                print(f"warning: cannot stat {rel_file}: {exc}", file=sys.stderr)
                continue
            rows.append({
                "path": rel_file,
                "kind": full.suffix.lower().lstrip(".") or "none",
                "area": area_of(rel_file, area_depth),
                "size_bytes": str(stat.st_size),
                "modified": datetime.fromtimestamp(
                    stat.st_mtime, tz=timezone.utc
                ).strftime("%Y-%m-%d"),
                "sha256": sha256_file(full) if hash_files else "",
                "family": "",
                "notes": "",
            })

    rows.sort(key=lambda r: r["path"])
    folders.sort()
    return rows, folders


def render_csv(rows: list[dict]) -> str:
    """Byte-stable CSV: fixed columns, sorted rows, LF newlines."""
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n",
                            extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row.get(k, "") for k in FIELDS})
    return buf.getvalue()


def rows_hash(rows: list[dict]) -> str:
    """Hash over identity + content only.

    Judgement columns, mtime, and size are excluded: a semantic label added by
    hand must not register as drift, and a touched-but-unchanged file is not a
    change. Falls back to size + mtime for rows built with --no-hash.
    """
    parts = []
    for row in sorted(rows, key=lambda r: npath(r["path"])):
        content = row.get("sha256") or f"{row.get('size_bytes', '')}|{row.get('modified', '')}"
        parts.append(f"{npath(row['path'])}\x1f{content}")
    return hashlib.sha256("\x1e".join(parts).encode("utf-8")).hexdigest()


def render_tree(rows, folders, root_label: str, collapse_threshold: int):
    """Indented hierarchy, collapsing large homogeneous leaf folders.

    A folder with no subfolders and more than `collapse_threshold` files is
    shown as one summary line. This is what keeps a 300-PDF sources folder
    from consuming the entire map while a genuinely nested area stays visible.
    """
    files_by_dir: dict[str, list[str]] = {}
    for r in rows:
        parent = r["path"].rsplit("/", 1)[0] if "/" in r["path"] else ""
        files_by_dir.setdefault(parent, []).append(r["path"].rsplit("/", 1)[-1])

    subdirs_of: dict[str, list[str]] = {}
    for f in folders:
        parent = f.rsplit("/", 1)[0] if "/" in f else ""
        subdirs_of.setdefault(parent, []).append(f)

    collapsed: dict[str, str] = {}
    for d in folders:
        kids = files_by_dir.get(d, [])
        if not subdirs_of.get(d) and len(kids) > collapse_threshold:
            breakdown = Counter(Path(k).suffix.lower() or "(no ext)" for k in kids)
            summary = ", ".join(f"{n}\u00d7{ext}" for ext, n in breakdown.most_common(3))
            if len(breakdown) > 3:
                summary += ", \u2026"
            collapsed[d] = f"[{len(kids)} files: {summary} \u2014 see PROJECT_INVENTORY.csv]"

    def inside_collapsed(path: str) -> bool:
        return any(path.startswith(c + "/") for c in collapsed)

    entries = sorted(
        [(f, "dir") for f in folders] + [(r["path"], "file") for r in rows],
        key=lambda e: e[0],
    )

    lines = [f"{root_label}/"]
    for path, kind in entries:
        if inside_collapsed(path):
            continue
        depth = path.count("/")
        name = path.split("/")[-1]
        indent = "  " * (depth + 1)
        if kind == "dir":
            note = f"  {collapsed[path]}" if path in collapsed else ""
            lines.append(f"{indent}{name}/{note}")
        else:
            lines.append(f"{indent}{name}")
    return "\n".join(lines), len(collapsed)


def read_inventory(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def cmd_build(args) -> int:
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2

    # Default outputs belong to the project root, never to the working directory.
    out_path = Path(args.out) if args.out else root / "PROJECT_INVENTORY.csv"
    tree_out = None if args.tree_out == "" else (
        Path(args.tree_out) if args.tree_out else root / "PROJECT_HIERARCHY.txt")

    patterns = DEFAULT_EXCLUDES + list(args.exclude) + SELF_OUTPUTS
    if tree_out:
        patterns.append(tree_out.name)

    rows, folders = walk(root, patterns, not args.no_hash, args.area_depth)

    # Carry judgement columns forward from a previous inventory, matched by path.
    if out_path.is_file() and not args.reset_judgements:
        prev = {npath(r["path"]): r for r in read_inventory(out_path)}
        carried = 0
        for row in rows:
            old = prev.get(row["path"])
            if not old:
                continue
            for field in JUDGEMENT_FIELDS:
                if old.get(field):
                    row[field] = old[field]
                    carried += 1
        if carried:
            print(f"carried over:     {carried} judgement values from the previous inventory")

    out_path.write_text(render_csv(rows), encoding="utf-8", newline="")

    depth = max((r["path"].count("/") for r in rows), default=0)
    tree, n_collapsed = render_tree(rows, folders, args.root_label or root.name,
                                    args.collapse_threshold)
    if tree_out:
        tree_out.write_text(tree + "\n", encoding="utf-8", newline="")

    tree_lines = len(tree.splitlines())
    fits = tree_lines <= args.tree_line_budget and depth <= args.max_depth

    print(f"files:            {len(rows)}")
    print(f"folders:          {len(folders)}")
    print(f"max depth:        {depth}")
    print(f"collapsed areas:  {n_collapsed}")
    print(f"tree lines:       {tree_lines} (budget {args.tree_line_budget})")
    print(f"inventory_hash:   {rows_hash(rows)}")
    print(f"hash method:      sha256 over path+content (inventory.py v{SCRIPT_VERSION})")
    print(f"area depth:       {args.area_depth}")
    print(f"verified:         {datetime.now(timezone.utc).strftime('%Y-%m-%d')}")
    print(f"written:          {out_path}")
    if tree_out:
        print(f"tree written:     {tree_out}")
    print("scale decision:   " + ("include the full tree in the map" if fits
          else "summarise further; full enumeration stays in the sidecar"))
    return 0


def cmd_check(args) -> int:
    root = Path(args.root).resolve()
    inv_path = Path(args.inventory) if args.inventory else root / "PROJECT_INVENTORY.csv"
    if not inv_path.is_file():
        print(f"error: no inventory at {inv_path}", file=sys.stderr)
        return 2

    old_rows = read_inventory(inv_path)
    old = {npath(r["path"]): r for r in old_rows}
    had_hashes = any(r.get("sha256") for r in old_rows)

    patterns = DEFAULT_EXCLUDES + list(args.exclude) + SELF_OUTPUTS
    new_rows, _ = walk(root, patterns, had_hashes, args.area_depth)
    new = {npath(r["path"]): r for r in new_rows}

    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    changed = sorted(
        p for p in set(old) & set(new)
        if (had_hashes and old[p].get("sha256") != new[p]["sha256"])
        or (not had_hashes and old[p].get("size_bytes") != new[p]["size_bytes"])
    )

    recorded = rows_hash(old_rows)
    current = rows_hash(new_rows)

    print(f"recorded_hash:    {recorded}")
    print(f"current_hash:     {current}")
    print("status:           " + ("CURRENT" if recorded == current else "STALE"))
    print(f"added:            {len(added)}")
    print(f"removed:          {len(removed)}")
    print(f"modified:         {len(changed)}")
    print(f"unchanged:        {len(set(old) & set(new)) - len(changed)}")

    labelled = sum(1 for r in old_rows if r.get("family"))
    if labelled:
        lost = sum(1 for p in removed if old[p].get("family"))
        suffix = f" ({lost} of them removed \u2014 revise the map's core elements)" if lost else ""
        print(f"labelled rows:    {labelled}{suffix}")

    for label, items in (("+ added", added), ("- removed", removed), ("~ modified", changed)):
        for p in items[: args.limit]:
            print(f"{label}: {p}")
        if len(items) > args.limit:
            print(f"{label}: ... and {len(items) - args.limit} more")

    return 0 if recorded == current else 1


def cmd_hash(args) -> int:
    inv_path = Path(args.inventory)
    if not inv_path.is_file():
        print(f"error: no inventory at {inv_path}", file=sys.stderr)
        return 2
    print(rows_hash(read_inventory(inv_path)))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", default=".", help="project root (default: current directory)")
    common.add_argument("--exclude", action="append", default=[],
                        help="additional glob or folder to exclude; repeatable")
    common.add_argument("--area-depth", type=int, default=1,
                        help="path segments used as the grouping key (default 1; use 2 "
                             "where the meaningful split is one level down, e.g. "
                             "Daten/roh vs Daten/ausgewertet)")

    b = sub.add_parser("build", parents=[common], help="write PROJECT_INVENTORY.csv")
    b.add_argument("--out", default=None,
                   help="inventory CSV (default: PROJECT_INVENTORY.csv in --root)")
    b.add_argument("--tree-out", default=None,
                   help="where to write the indented hierarchy, a scratch file for the map "
                        "(default: PROJECT_HIERARCHY.txt in --root; \"\" writes none)")
    b.add_argument("--root-label", default=None, help="portable root name used in the tree")
    b.add_argument("--no-hash", action="store_true",
                   help="skip content hashing (faster, weaker drift detection)")
    b.add_argument("--collapse-threshold", type=int, default=25,
                   help="collapse a subfolder-free folder holding more than this many files")
    b.add_argument("--tree-line-budget", type=int, default=150,
                   help="lines of tree that fit readably in the map, after collapsing")
    b.add_argument("--max-depth", type=int, default=6,
                   help="depth beyond which the tree needs further summarising")
    b.add_argument("--reset-judgements", action="store_true",
                   help="discard family/notes values from the previous inventory")
    b.set_defaults(func=cmd_build)

    c = sub.add_parser("check", parents=[common], help="compare project against an inventory")
    c.add_argument("--inventory", default=None,
                   help="inventory to compare against (default: PROJECT_INVENTORY.csv in --root)")
    c.add_argument("--limit", type=int, default=20, help="max paths listed per drift category")
    c.set_defaults(func=cmd_check)

    h = sub.add_parser("hash", help="print the hash of an existing inventory")
    h.add_argument("--inventory", default="PROJECT_INVENTORY.csv")
    h.set_defaults(func=cmd_hash)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    # Allow piping into head/less without a BrokenPipeError traceback.
    try:
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    except (AttributeError, ValueError):
        pass
    sys.exit(main())
