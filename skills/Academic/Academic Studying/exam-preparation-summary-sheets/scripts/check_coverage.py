#!/usr/bin/env python3
"""Validate a course-coverage contract and optional final guide.

The contract is authoritative only after visual confirmation against the source
inventory. This checker validates IDs and references, permits an empty optional
assessment-evidence list, and can confirm that every topic has a visible chapter
anchor in a DOCX, ODT, TXT, Markdown, or extractable PDF guide.

Examples
--------
    python check_coverage.py --contract coverage.json
    python check_coverage.py --contract coverage.json --document guide.docx

Exit codes: 0 = passed, 1 = missing topic anchors, 2 = invalid or unconfirmed
contract, unreadable input, or unavailable PDF extraction.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any


def die(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(2)


def xml_to_text(raw: bytes) -> str:
    text = raw.decode("utf-8", "replace")
    text = re.sub(r"</(?:w:p|text:p|text:h)>|<w:br[^>]*/>", "\n", text)
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text)


def pdf_text(path: Path) -> tuple[str, str]:
    attempts: list[str] = []

    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(str(path))
        text = "\n\f\n".join((page.extract_text() or "") for page in reader.pages)
        if text.strip():
            return text, "pypdf"
        attempts.append("pypdf returned no text")
    except Exception as exc:
        attempts.append(f"pypdf unavailable/failed: {exc}")

    try:
        from PyPDF2 import PdfReader  # type: ignore

        reader = PdfReader(str(path))
        text = "\n\f\n".join((page.extract_text() or "") for page in reader.pages)
        if text.strip():
            return text, "PyPDF2"
        attempts.append("PyPDF2 returned no text")
    except Exception as exc:
        attempts.append(f"PyPDF2 unavailable/failed: {exc}")

    executable = shutil.which("pdftotext")
    if executable:
        try:
            result = subprocess.run(
                [executable, "-layout", str(path), "-"],
                capture_output=True,
                text=True,
                check=True,
            )
            if result.stdout.strip():
                return result.stdout, "pdftotext"
            attempts.append("pdftotext returned no text")
        except (OSError, subprocess.CalledProcessError) as exc:
            attempts.append(f"pdftotext failed: {exc}")

    die("cannot extract PDF text; use DOCX/ODT/TXT/Markdown or provide an available PDF reader. " + "; ".join(attempts))


def read_text(path: Path) -> tuple[str, str]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return pdf_text(path)
    if suffix == ".docx":
        try:
            with zipfile.ZipFile(path) as archive:
                return xml_to_text(archive.read("word/document.xml")), "DOCX XML"
        except (OSError, KeyError, zipfile.BadZipFile) as exc:
            die(f"cannot read DOCX {path}: {exc}")
    if suffix == ".odt":
        try:
            with zipfile.ZipFile(path) as archive:
                return xml_to_text(archive.read("content.xml")), "ODT XML"
        except (OSError, KeyError, zipfile.BadZipFile) as exc:
            die(f"cannot read ODT {path}: {exc}")
    if suffix in (".txt", ".md", ""):
        try:
            return path.read_text(encoding="utf-8", errors="replace"), "plain text"
        except OSError as exc:
            die(f"cannot read {path}: {exc}")
    die(f"unsupported document format: {suffix or '(none)'}")


def folded(value: str) -> str:
    value = unicodedata.normalize("NFC", value).casefold()
    return re.sub(r"\s+", " ", value).strip()


def load_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        die(f"cannot read contract {path}: {exc}")
    if not isinstance(data, dict) or data.get("version") != 1:
        die("contract must be a JSON object with version 1")
    return data


def require_nonempty_string(item: dict[str, Any], field: str, context: str) -> str:
    value = item.get(field)
    if not isinstance(value, str) or not value.strip():
        die(f"{context} requires a non-empty {field}")
    return value.strip()


def validate_contract(contract: dict[str, Any], allow_unconfirmed: bool) -> None:
    if not contract.get("confirmed") and not allow_unconfirmed:
        die("contract is not confirmed; compare it with the source inventory first")
    if not contract.get("confirmed"):
        print("warning: validating an unconfirmed contract for diagnosis only", file=sys.stderr)

    materials = contract.get("materials")
    topics = contract.get("topics")
    assessments = contract.get("assessment_evidence", [])
    if not isinstance(materials, list) or not materials:
        die("contract requires a non-empty materials list")
    if not isinstance(topics, list) or not topics:
        die("contract requires a non-empty topics list")
    if not isinstance(assessments, list):
        die("assessment_evidence must be a list when present")

    material_ids: set[str] = set()
    for material in materials:
        if not isinstance(material, dict):
            die("every material must be an object")
        material_id = require_nonempty_string(material, "id", "material")
        require_nonempty_string(material, "source", f"material {material_id}")
        if material_id in material_ids:
            die(f"duplicate material id: {material_id}")
        material_ids.add(material_id)

    topic_ids: set[str] = set()
    for topic in topics:
        if not isinstance(topic, dict):
            die("every topic must be an object")
        topic_id = require_nonempty_string(topic, "id", "topic")
        require_nonempty_string(topic, "title", f"topic {topic_id}")
        if topic_id in topic_ids:
            die(f"duplicate topic id: {topic_id}")
        topic_ids.add(topic_id)

        anchors = topic.get("chapter_anchors")
        if not isinstance(anchors, list) or not anchors or any(not str(a).strip() for a in anchors):
            die(f"topic {topic_id} requires at least one chapter anchor")
        evidence = topic.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            die(f"topic {topic_id} requires at least one evidence entry")
        for entry in evidence:
            if not isinstance(entry, dict):
                die(f"topic {topic_id} has a non-object evidence entry")
            require_nonempty_string(entry, "kind", f"topic {topic_id} evidence")
            material_id = require_nonempty_string(entry, "material_id", f"topic {topic_id} evidence")
            if material_id not in material_ids:
                die(f"topic {topic_id} references unknown material: {material_id}")

    assessment_ids: set[str] = set()
    for item in assessments:
        if not isinstance(item, dict):
            die("every assessment_evidence entry must be an object")
        item_id = require_nonempty_string(item, "id", "assessment evidence")
        kind = require_nonempty_string(item, "kind", f"assessment evidence {item_id}")
        material_id = require_nonempty_string(item, "material_id", f"assessment evidence {item_id}")
        task = require_nonempty_string(item, "task", f"assessment evidence {item_id}")
        if item_id in assessment_ids:
            die(f"duplicate assessment evidence id: {item_id}")
        assessment_ids.add(item_id)
        if material_id not in material_ids:
            die(f"assessment evidence {item_id} references unknown material: {material_id}")
        linked_topics = item.get("topics")
        if not isinstance(linked_topics, list) or not linked_topics:
            die(f"assessment evidence {item_id} requires at least one topic")
        unknown = [topic for topic in linked_topics if topic not in topic_ids]
        if unknown:
            die(f"assessment evidence {item_id} references unknown topics: {', '.join(unknown)}")
        if "past-exam" in kind and not str(item.get("exam_id", "")).strip():
            die(f"past-exam evidence {item_id} requires exam_id")
        if not task:
            die(f"assessment evidence {item_id} requires task")


def report_contract(contract: dict[str, Any]) -> None:
    kinds = Counter(
        entry.get("kind", "unknown")
        for topic in contract["topics"]
        for entry in topic.get("evidence", [])
    )
    print(f"Materials: {len(contract['materials'])}")
    print(f"Topics: {len(contract['topics'])}")
    print(f"Assessment evidence entries: {len(contract.get('assessment_evidence', []))}")
    if kinds:
        print("Topic evidence: " + ", ".join(f"{kind}={count}" for kind, count in sorted(kinds.items())))


def check_document(contract: dict[str, Any], document: Path) -> int:
    text, method = read_text(document)
    haystack = folded(text)
    missing: list[tuple[str, list[str]]] = []
    for topic in contract["topics"]:
        anchors = [str(anchor) for anchor in topic["chapter_anchors"]]
        if not any(folded(anchor) in haystack for anchor in anchors):
            missing.append((topic["id"], anchors))

    print(f"Document extraction: {method}")
    print(f"Covered topic anchors: {len(contract['topics']) - len(missing)}/{len(contract['topics'])}")
    for topic_id, anchors in missing:
        print(f"  MISSING {topic_id}: expected one of {anchors}")
    if missing:
        return 1
    print("Coverage check passed against the confirmed contract.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contract", required=True, type=Path)
    parser.add_argument("--document", type=Path)
    parser.add_argument("--allow-unconfirmed", action="store_true")
    args = parser.parse_args()

    for path in filter(None, (args.contract, args.document)):
        if not path.exists():
            die(f"path does not exist: {path}")

    contract = load_json(args.contract)
    validate_contract(contract, args.allow_unconfirmed)
    report_contract(contract)
    if args.document:
        return check_document(contract, args.document)
    print("Contract structure is valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
