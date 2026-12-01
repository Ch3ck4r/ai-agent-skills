#!/usr/bin/env python3
"""Seed or verify a confirmed completeness contract for exam solutions.

The final authority is a JSON contract that was visually checked against each
paper. Automatic extraction is only a draft aid. The contract route uses the
Python standard library and therefore does not require a particular PDF tool.

Examples
--------
Seed a draft from one or more readable papers::

    python check_completeness.py --exam paper.pdf --write-contract contract.json

An existing contract file is never replaced silently: --write-contract refuses a
file that exists unless --overwrite is given, and it writes through a temporary
file.

Verify a combined solution against a confirmed contract::

    python check_completeness.py --contract contract.json --solution solution.docx

Input formats: PDF, DOCX, ODT, TXT and Markdown. PDF extraction tries optional
Python readers already installed, then an available ``pdftotext`` executable.
DOCX and ODT are read in their current view through office_text.py, which must
sit next to this script: text in pending tracked deletions does not count.
Scans without embedded text should use a manually completed contract.

Exit codes: 0 = check passed or draft written, 1 = expected content missing,
2 = invalid input, unconfirmed contract, or unavailable extraction capability.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path
from typing import Any


TASK_WORD = re.compile(
    r"^\s*(?:aufgabe|task|question|exercise|problem|frage|q)\s*"
    r"(?P<num>\d{1,3})\s*[\(\[]?\s*(?P<letter>[a-z])?\s*[\)\]]?"
    r"(?=\s|[.:\-–—]|$)",
    re.IGNORECASE,
)
NUMBERED_SUBTASK = re.compile(
    r"^\s*(?P<num>\d{1,2})\s*[\(\[]?\s*(?P<letter>[a-h])\s*[\)\]]?"
    r"(?=\s|[.:\-–—]|$)",
    re.IGNORECASE,
)
LETTER_ONLY = re.compile(
    r"^\s*[\(\[]?\s*(?P<letter>[a-h])\s*[\)\]]\s*",
    re.IGNORECASE,
)
MARKS = re.compile(
    r"\(\s*(\d{1,3}(?:[.,]\d+)?)\s*"
    r"(?:punkte?|p\.?|marks?|points?|pts?)\s*\)",
    re.IGNORECASE,
)


def die(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(2)


def warn(message: str) -> None:
    print(f"warning: {message}", file=sys.stderr)


def read_office(path: Path) -> tuple[str, str]:
    """DOCX or ODT in its current view, through office_text.py next to this script."""
    here = str(Path(__file__).resolve().parent)
    if here not in sys.path:
        sys.path.insert(0, here)
    try:
        from office_text import OfficeTextError, read_office_text
    except ImportError:
        die("office_text.py must sit next to this script to read DOCX or ODT files")
    try:
        return read_office_text(path)
    except OfficeTextError as exc:
        die(str(exc))


def same_file(first: Path, second: Path) -> bool:
    try:
        return first.samefile(second)
    except OSError:
        return first.resolve() == second.resolve()


def write_contract(contract: dict[str, Any], target: Path, inputs: list[Path], overwrite: bool) -> None:
    """Write the draft without replacing an input or, unless asked, an existing file."""
    for other in inputs:
        if same_file(target, other):
            die(f"--write-contract must not point at an input file: {target}")
    if target.exists():
        if not overwrite:
            die(f"{target} exists; a confirmed contract would be lost. "
                "Choose a new file name, or pass --overwrite to replace it.")
        try:
            old = json.loads(target.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            old = None
        if isinstance(old, dict) and old.get("confirmed"):
            warn(f"replacing the confirmed contract {target} with an unconfirmed draft")
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=target.parent, prefix=f".{target.name}.", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(json.dumps(contract, ensure_ascii=False, indent=2) + "\n")
        os.replace(temporary, target)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def pdf_text(path: Path) -> tuple[str, str]:
    attempts: list[str] = []

    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(str(path))
        text = "\n\f\n".join((page.extract_text() or "") for page in reader.pages)
        if text.strip():
            return text, "pypdf"
        attempts.append("pypdf returned no embedded text")
    except Exception as exc:  # optional dependency or unreadable PDF
        attempts.append(f"pypdf unavailable/failed: {exc}")

    try:
        from PyPDF2 import PdfReader  # type: ignore

        reader = PdfReader(str(path))
        text = "\n\f\n".join((page.extract_text() or "") for page in reader.pages)
        if text.strip():
            return text, "PyPDF2"
        attempts.append("PyPDF2 returned no embedded text")
    except Exception as exc:
        attempts.append(f"PyPDF2 unavailable/failed: {exc}")

    try:
        import fitz  # type: ignore

        with fitz.open(str(path)) as doc:
            text = "\n\f\n".join(page.get_text("text") for page in doc)
        if text.strip():
            return text, "PyMuPDF"
        attempts.append("PyMuPDF returned no embedded text")
    except Exception as exc:
        attempts.append(f"PyMuPDF unavailable/failed: {exc}")

    executable = shutil.which("pdftotext")
    if executable:
        try:
            out = subprocess.run(
                [executable, "-layout", str(path), "-"],
                capture_output=True,
                text=True,
                check=True,
            )
            if out.stdout.strip():
                return out.stdout, "pdftotext"
            attempts.append("pdftotext returned no embedded text")
        except (OSError, subprocess.CalledProcessError) as exc:
            attempts.append(f"pdftotext failed: {exc}")

    warn("; ".join(attempts))
    return "", "none (visual/manual contract required)"


def read_text(path: Path) -> tuple[str, str]:
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        return pdf_text(path)

    if suffix in (".docx", ".odt"):
        return read_office(path)

    if suffix in (".md", ".txt", ""):
        try:
            return path.read_text(encoding="utf-8", errors="replace"), "plain text"
        except OSError as exc:
            die(f"cannot read {path}: {exc}")

    die(f"unsupported input format: {suffix or '(none)'}")


def normalise_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    return re.sub(r"[ \t]+", " ", text)


def normalise_label(label: str) -> str:
    label = unicodedata.normalize("NFC", str(label)).casefold().strip()
    label = re.sub(r"^(?:aufgabe|task|question|exercise|problem|frage|q)\s*", "", label)
    return re.sub(r"[^0-9a-z]+", "", label)


def sort_key(label: str) -> tuple[int, str]:
    match = re.match(r"(\d+)([a-z]*)", label)
    return (int(match.group(1)), match.group(2)) if match else (999999, label)


def find_tasks(text: str, custom_pattern: re.Pattern[str] | None = None) -> list[dict[str, str]]:
    text = normalise_text(text)
    if custom_pattern is not None:
        labels = {normalise_label(match.group(1)) for match in custom_pattern.finditer(text)}
        return [{"label": label} for label in sorted(filter(None, labels), key=sort_key)]

    lines = text.splitlines()
    records: dict[str, dict[str, str]] = {}
    current_task: str | None = None

    for index, line in enumerate(lines):
        label: str | None = None
        task_match = TASK_WORD.match(line)
        if task_match:
            current_task = task_match.group("num")
            letter = task_match.group("letter") or ""
            label = f"{current_task}{letter.casefold()}"
        else:
            numbered = NUMBERED_SUBTASK.match(line)
            if numbered:
                current_task = numbered.group("num")
                label = f"{current_task}{numbered.group('letter').casefold()}"
            elif current_task:
                letter_only = LETTER_ONLY.match(line)
                if letter_only:
                    label = f"{current_task}{letter_only.group('letter').casefold()}"

        if not label:
            continue

        label = normalise_label(label)
        window = " ".join(lines[index : index + 4])
        mark_hit = MARKS.search(window)
        record = {"label": label}
        if mark_hit:
            record["marks"] = mark_hit.group(1)
        records.setdefault(label, record)

    # A parent task is not an answerable item when lettered children exist.
    labels = set(records)
    for label in list(labels):
        if label.isdigit() and any(other.startswith(label) and other != label for other in labels):
            records.pop(label, None)

    return [records[label] for label in sorted(records, key=sort_key)]


def slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value).strip("-").lower()
    return value or "exam"


def seed_contract(
    exams: list[Path], exam_ids: list[str] | None, pattern: re.Pattern[str] | None
) -> dict[str, Any]:
    if exam_ids and len(exam_ids) != len(exams):
        die("the number of --exam-id values must match the number of --exam values")

    entries: list[dict[str, Any]] = []
    used_ids: set[str] = set()
    for index, path in enumerate(exams):
        text, method = read_text(path)
        exam_id = exam_ids[index] if exam_ids else slug(path.stem)
        if exam_id in used_ids:
            die(f"duplicate exam id: {exam_id}")
        used_ids.add(exam_id)
        tasks = find_tasks(text, pattern) if text.strip() else []
        entries.append(
            {
                "id": exam_id,
                "title": path.stem,
                "source": str(path),
                "anchors": [path.stem],
                "question_status": "unverified",
                "extraction": method,
                "tasks": tasks,
            }
        )

    return {"version": 1, "confirmed": False, "exams": entries}


def load_contract(path: Path) -> dict[str, Any]:
    try:
        contract = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        die(f"cannot read contract {path}: {exc}")
    if not isinstance(contract, dict) or contract.get("version") != 1:
        die("contract must be a JSON object with version 1")
    exams = contract.get("exams")
    if not isinstance(exams, list) or not exams:
        die("contract must contain a non-empty exams list")

    seen_ids: set[str] = set()
    for exam in exams:
        if not isinstance(exam, dict) or not str(exam.get("id", "")).strip():
            die("every exam needs a stable id")
        exam_id = str(exam["id"])
        if exam_id in seen_ids:
            die(f"duplicate exam id in contract: {exam_id}")
        seen_ids.add(exam_id)
        tasks = exam.get("tasks")
        if not isinstance(tasks, list) or not tasks:
            die(f"exam {exam_id} has no tasks; complete the contract visually")
        labels = [normalise_label(task.get("label", "")) for task in tasks if isinstance(task, dict)]
        if len(labels) != len(tasks) or any(not label for label in labels):
            die(f"exam {exam_id} contains a task without a valid label")
        if len(labels) != len(set(labels)):
            die(f"exam {exam_id} contains duplicate task labels")
    return contract


def anchor_position(text: str, exam: dict[str, Any]) -> tuple[int | None, str | None]:
    candidates = list(exam.get("anchors") or [])
    if exam.get("title"):
        candidates.append(str(exam["title"]))
    positions: list[tuple[int, str]] = []
    folded = normalise_text(text).casefold()
    for anchor in candidates:
        anchor_text = normalise_text(str(anchor)).casefold().strip()
        if not anchor_text:
            continue
        position = folded.find(anchor_text)
        if position >= 0:
            positions.append((position, str(anchor)))
    return min(positions, default=(None, None), key=lambda item: item[0])


def verify_contract(
    contract: dict[str, Any], solution: Path, allow_unconfirmed: bool, pattern: re.Pattern[str] | None
) -> int:
    if not contract.get("confirmed") and not allow_unconfirmed:
        die("contract is not confirmed; compare it visually with the paper first")
    if not contract.get("confirmed"):
        warn("using an unconfirmed contract for diagnosis only")

    solution_text, method = read_text(solution)
    solution_text = normalise_text(solution_text)
    exams = contract["exams"]

    located: list[tuple[int, dict[str, Any], str]] = []
    missing_exam_anchors: list[str] = []
    for exam in exams:
        position, matched_anchor = anchor_position(solution_text, exam)
        has_anchors = bool(exam.get("anchors") or exam.get("title"))
        if position is None:
            if len(exams) == 1 and not has_anchors:
                located.append((0, exam, "<whole document>"))
            elif len(exams) == 1:
                # A single-exam solution may omit a redundant exam heading.
                located.append((0, exam, "<whole document; anchor not found>"))
            else:
                missing_exam_anchors.append(str(exam["id"]))
        else:
            located.append((position, exam, matched_anchor or ""))

    located.sort(key=lambda item: item[0])
    failures = 0
    if missing_exam_anchors:
        failures += len(missing_exam_anchors)
        print("Missing exam sections/anchors: " + ", ".join(missing_exam_anchors))

    print(f"Solution extraction: {method}")
    for index, (start, exam, matched_anchor) in enumerate(located):
        end = located[index + 1][0] if index + 1 < len(located) else len(solution_text)
        section = solution_text[start:end]
        found = {normalise_label(item["label"]) for item in find_tasks(section, pattern)}

        expected: list[str] = []
        missing: list[str] = []
        for task in exam["tasks"]:
            label = normalise_label(task["label"])
            expected.append(label)
            aliases = [normalise_label(alias) for alias in task.get("aliases", [])]
            if label not in found and not any(alias in found for alias in aliases):
                missing.append(label)

        covered = len(expected) - len(missing)
        print(
            f"{exam['id']}: {covered}/{len(expected)} tasks covered "
            f"(section: {matched_anchor})"
        )
        if missing:
            failures += len(missing)
            print("  MISSING: " + ", ".join(missing))

    if failures:
        print(f"Completeness check failed with {failures} missing item(s).")
        return 1
    print("Completeness check passed against the confirmed contract.")
    return 0


def print_draft(contract: dict[str, Any]) -> None:
    for exam in contract["exams"]:
        print(f"{exam['id']} ({exam['extraction']}): {len(exam['tasks'])} task(s)")
        for task in exam["tasks"]:
            marks = f" — {task['marks']} marks" if task.get("marks") else ""
            print(f"  {task['label']}{marks}")
        if not exam["tasks"]:
            print("  no labels found — inspect visually and complete the contract manually")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exam", action="append", type=Path, help="exam source; repeatable")
    parser.add_argument("--exam-id", action="append", help="stable ID corresponding to --exam")
    parser.add_argument("--write-contract", type=Path, help="write an unconfirmed JSON draft")
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="allow --write-contract to replace an existing file",
    )
    parser.add_argument("--contract", type=Path, help="confirmed JSON completeness contract")
    parser.add_argument("--solution", type=Path, help="solution document to verify")
    parser.add_argument("--pattern", help="custom regex; group 1 must be the task label")
    parser.add_argument(
        "--allow-unconfirmed",
        action="store_true",
        help="diagnostic only: permit verification with an unconfirmed contract",
    )
    args = parser.parse_args()

    if args.contract and args.exam:
        die("use either --contract or --exam, not both")
    if not args.contract and not args.exam:
        die("provide --contract or at least one --exam")
    for path in list(args.exam or []) + list(filter(None, [args.contract, args.solution])):
        if not path.exists():
            die(f"path does not exist: {path}")

    try:
        pattern = re.compile(args.pattern) if args.pattern else None
    except re.error as exc:
        die(f"invalid --pattern: {exc}")

    if args.contract:
        contract = load_contract(args.contract)
        if not args.solution:
            print_draft(contract)
            return 0
        return verify_contract(contract, args.solution, args.allow_unconfirmed, pattern)

    contract = seed_contract(args.exam, args.exam_id, pattern)
    print_draft(contract)
    if args.write_contract:
        inputs = list(args.exam) + ([args.solution] if args.solution else [])
        write_contract(contract, args.write_contract, inputs, args.overwrite)
        print(f"Draft contract written to {args.write_contract}")
        print("Visually compare it with every paper, correct it, then set confirmed to true.")

    if args.solution:
        warn("direct exam-to-solution checking is heuristic; use a confirmed contract for final QA")
        return verify_contract(contract, args.solution, True, pattern)
    return 0


if __name__ == "__main__":
    sys.exit(main())
