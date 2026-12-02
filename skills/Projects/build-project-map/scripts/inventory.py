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

Local inventories keep their original CSV and digest. Mixed inventories append
cloud evidence columns and fold provider observations into the digest. Human
labels and the date on which the same evidence was observed are excluded.

Usage
-----
    python inventory.py build --root . --root-label my-project
    python inventory.py check --root .
    python inventory.py hash --inventory PROJECT_INVENTORY.csv

Default build outputs and the check inventory belong to --root, even from another directory.
Check exits with 0 for unchanged, 1 for drift, 2 for an error, or 3 for
incomplete cloud verification with no detected drift.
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
import tempfile
import unicodedata
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

# The sibling module must load under `python -I` and from any working directory.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cloud_sources as cloud  # noqa: E402

SCRIPT_VERSION = "3"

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
            rel_child = npath(f"{rel_dir}/{d}" if rel_dir else d)
            if is_excluded(npath(d), rel_child, patterns):
                continue
            kept.append(d)
            folders.append(rel_child)
        dirnames[:] = kept

        for f in sorted(filenames):
            rel_file = npath(f"{rel_dir}/{f}" if rel_dir else f)
            if is_excluded(npath(f), rel_file, patterns):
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
    fields = FIELDS + cloud.CLOUD_FIELDS if any(r.get("source") for r in rows) else FIELDS
    writer = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n",
                            extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return buf.getvalue()


def rows_hash(rows: list[dict]) -> str:
    """Keep the v2 local digest and extend it with recorded cloud evidence."""
    local = sorted((r for r in rows if not r.get("source")), key=lambda r: npath(r["path"]))
    parts = [f"{npath(r['path'])}\x1f{signature(r)}" for r in local]
    digest = hashlib.sha256("\x1e".join(parts).encode("utf-8")).hexdigest()
    return cloud.extend_hash(digest, [r for r in rows if r.get("source")])


def signature(row):
    if row.get("source"):
        return cloud.fingerprint(row)
    return row.get("sha256") or f"{row.get('size_bytes', '')}|{row.get('modified', '')}"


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
    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        names = reader.fieldnames or []
        columns = set(names)
        if len(columns) != len(names) or columns not in (set(FIELDS), set(FIELDS + cloud.CLOUD_FIELDS)):
            raise ValueError(f"{path}: custom inventory schema; retain it and build to a fresh --out for migration")
        rows = list(reader)
    if any(None in r or None in r.values() or not r["path"] for r in rows):
        raise ValueError(f"{path}: malformed inventory row")
    for row in rows:
        if not row.get("source"):
            row["path"] = npath(row["path"])
    keys = {cloud.identity(r) for r in rows}
    if len(keys) != len(rows) or any(source and (source, "") not in keys for source, item in keys):
        raise ValueError(f"{path}: duplicate identities or missing cloud root")
    return rows


def scan_patterns(args, root, *outputs):
    patterns = DEFAULT_EXCLUDES + list(args.exclude) + SELF_OUTPUTS
    for name in (*outputs, args.cloud):
        if name and Path(name).resolve().is_relative_to(root):
            patterns.append(npath(Path(name).resolve().relative_to(root).as_posix()))
    return patterns


def write_atomic(path, content):
    temp = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                       dir=path.parent, suffix=".tmp", delete=False)
    temp_path = Path(temp.name)
    try:
        with temp:
            temp.write(content)
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)


@contextmanager
def writer_lock(path):
    """Serialise local builders targeting the same CSV, including partial refreshes."""
    key = hashlib.sha256(os.fsencode(os.path.normcase(str(path.resolve())))).hexdigest()
    lock = Path(tempfile.gettempdir()) / f"build-project-map-{key}.lock"
    with lock.open("a+b") as stream:
        try:
            if os.name == "nt":
                import msvcrt
                if stream.tell() == 0:
                    stream.write(b"\0")
                    stream.flush()
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise OSError(f"cannot acquire the inventory write lock for {path}; retry the build") from exc
        yield


def cmd_build(args) -> int:
    root = Path(args.root).resolve()
    if not root.is_dir():
        raise ValueError(f"{root} is not a directory")

    out_path = Path(args.out) if args.out else root / "PROJECT_INVENTORY.csv"
    tree_path = root / "PROJECT_HIERARCHY.txt"
    if args.tree_out is not None:
        tree_path = Path(args.tree_out) if args.tree_out else None
    with writer_lock(out_path):
        return build_inventory(args, root, out_path, tree_path)


def build_inventory(args, root, out_path, tree_path) -> int:
    targets = [Path(p).resolve() for p in (out_path, tree_path, args.cloud) if p]
    if len(targets) != len(set(targets)):
        raise ValueError("inventory, hierarchy and observation input need distinct paths")
    previous = read_inventory(out_path) if out_path.is_file() else []
    cloud_rows, unverified = cloud.merge(previous, args.cloud, args.remove_source)
    patterns = scan_patterns(args, root, out_path, tree_path)
    local, folders = walk(root, patterns, not args.no_hash, args.area_depth)
    rows = local + cloud_rows
    if args.reset_judgements:
        for row in rows:
            for field in JUDGEMENT_FIELDS:
                row[field] = ""
    elif previous:
        prev = {cloud.identity(r): r for r in previous}
        carried = 0
        for row in rows:
            old = prev.get(cloud.identity(row))
            if not old:
                continue
            for field in JUDGEMENT_FIELDS:
                if old.get(field):
                    row[field] = old[field]
                    carried += 1
        if carried:
            print(f"carried over:     {carried} judgement values from the previous inventory")

    depth = max((r["path"].count("/") for r in local), default=0)
    tree, n_collapsed = render_tree(local, folders, args.root_label or root.name,
                                    args.collapse_threshold)
    if tree_path:
        write_atomic(tree_path, tree + "\n")
    write_atomic(out_path, render_csv(rows))

    tree_lines = len(tree.splitlines())
    fits = tree_lines <= args.tree_line_budget and depth <= args.max_depth

    print(f"files:            {len(local)}")
    print(f"folders:          {len(folders)}")
    print(f"max depth:        {depth}")
    print(f"collapsed areas:  {n_collapsed}")
    print(f"tree lines:       {tree_lines} (budget {args.tree_line_budget})")
    print(f"inventory_hash:   {rows_hash(rows)}")
    if cloud_rows:
        sources = sum(not r["item_id"] for r in cloud_rows)
        print(f"cloud sources:    {sources} ({len(cloud_rows) - sources} known items)")
        print("limited or cached sources: " + (", ".join(unverified) or "none"))
        print(f"hash method:      local file state and cloud observations (inventory.py v{SCRIPT_VERSION})")
    else:
        print("hash method:      sha256 over path+content (inventory.py v2 local format)")
    print(f"area depth:       {args.area_depth}")
    scan_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    print(f"local scan:       {scan_date}" if cloud_rows else f"verified:         {scan_date}")
    print(f"written:          {out_path}")
    if tree_path:
        print(f"tree written:     {tree_path}")
    print("scale decision:   " + ("include the full tree in the map" if fits
          else "summarise further; full enumeration stays in the sidecar"))
    return 0


def cmd_check(args) -> int:
    root = Path(args.root).resolve()
    if not root.is_dir():
        raise ValueError(f"{root} is not a directory")
    inv_path = Path(args.inventory) if args.inventory else root / "PROJECT_INVENTORY.csv"
    if not inv_path.is_file():
        print(f"error: no inventory at {inv_path}", file=sys.stderr)
        return 2

    old_rows = read_inventory(inv_path)
    old = {cloud.identity(r): r for r in old_rows}
    had_hashes = any(r["sha256"] for r in old_rows if not r.get("source"))
    patterns = scan_patterns(args, root, inv_path, args.map)
    local, _ = walk(root, patterns, had_hashes, args.area_depth)
    cloud_rows, unverified = cloud.merge(old_rows, args.cloud, args.remove_source)
    new_rows = local + cloud_rows
    new = {cloud.identity(r): r for r in new_rows}

    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    changed = sorted(
        p for p in set(old) & set(new)
        if signature(old[p]) != signature(new[p])
    )

    recorded = rows_hash(old_rows)
    current = rows_hash(new_rows)

    print(f"recorded_hash:    {recorded}")
    print(f"current_hash:     {current}")
    map_path = Path(args.map) if args.map else inv_path.with_name("PROJECT_MAP.md")
    map_expected = args.map or cloud_rows or any(r.get("source") for r in old_rows)
    map_ok = cloud.map_matches(map_path, old_rows) if map_path.is_file() else not map_expected
    stale = recorded != current or not map_ok
    if not map_ok:
        print("map:              missing map or cloud source table differs from the saved inventory")
    if unverified:
        print("limited or cached sources: " + ", ".join(unverified))
    for row in cloud_rows:
        if not row["item_id"]:
            print(f"cloud evidence:   {row['source']} as of {row['observed_on']} ({row['verification']})")
    status = "STALE" if stale else ("PARTIAL" if unverified else "CURRENT")
    print(f"status:           {status}")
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
            source, item = p
            shown = f"{source}/{item or '(scope)'}" if source else item
            print(f"{label}: {shown}")
        if len(items) > args.limit:
            print(f"{label}: ... and {len(items) - args.limit} more")

    return 1 if stale else (3 if unverified else 0)


def cmd_hash(args) -> int:
    inv_path = Path(args.inventory)
    if not inv_path.is_file():
        print(f"error: no inventory at {inv_path}", file=sys.stderr)
        return 2
    print(rows_hash(read_inventory(inv_path)))
    return 0


def cmd_sources(args) -> int:
    table = cloud.source_table(read_inventory(Path(args.inventory)))
    if table:
        print(table)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", default=".", help="project root (default: current directory)")
    common.add_argument("--exclude", action="append", default=[],
                        help="additional glob or folder to exclude; repeatable")
    common.add_argument("--cloud", help="JSON observations from this run; see references/cloud-sources.md")
    common.add_argument("--remove-source", action="append", default=[], metavar="KEY",
                        help="explicitly take this cloud source out of inventory scope")
    common.add_argument("--area-depth", type=int, default=1,
                        help="path segments used as the grouping key (default 1; use 2 "
                             "where the meaningful split is one level down, e.g. "
                             "Daten/roh vs Daten/ausgewertet)")

    b = sub.add_parser("build", parents=[common], help="write PROJECT_INVENTORY.csv")
    b.add_argument("--out", help="inventory CSV (default: PROJECT_INVENTORY.csv in --root)")
    b.add_argument("--tree-out", help="hierarchy file (default: PROJECT_HIERARCHY.txt in --root; "
                                      "an empty string disables it)")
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
    c.add_argument("--inventory", help="saved CSV (default: PROJECT_INVENTORY.csv in --root)")
    c.add_argument("--map", help="map to verify (default: PROJECT_MAP.md beside the inventory)")
    c.add_argument("--limit", type=int, default=20, help="max paths listed per drift category")
    c.set_defaults(func=cmd_check)

    h = sub.add_parser("hash", help="print the hash of an existing inventory")
    h.add_argument("--inventory", default="PROJECT_INVENTORY.csv")
    h.set_defaults(func=cmd_hash)

    s = sub.add_parser("sources", help="print the Markdown cloud source table for the map")
    s.add_argument("--inventory", default="PROJECT_INVENTORY.csv")
    s.set_defaults(func=cmd_sources)

    args = parser.parse_args()
    try:
        return args.func(args)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    # Allow piping into head/less without a BrokenPipeError traceback.
    try:
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    except (AttributeError, ValueError):
        pass
    sys.exit(main())
