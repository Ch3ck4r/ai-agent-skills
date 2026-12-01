#!/usr/bin/env python3
"""office_text.py - text of a .docx or .odt in its current view (standard library only).

Current view: pending insertions are included; pending deletions and text moved
away are excluded, as in Word's "No Markup" view. Field instructions (the code of
a table of contents or a citation field) are excluded, field results included.
Paragraphs end with a line break, tabs and line breaks are kept, text boxes are
read once. In an .odt the tracked-changes region and comments are excluded.

The same copy ships with exam-preparation-summary-sheets and past-exam-solutions;
keep both identical.

As a module (the checkers import it from their own folder):
    from office_text import OfficeTextError, read_office_text
    text, method = read_office_text("guide.docx")
From the command line:
    python office_text.py FILE.docx|FILE.odt
"""

from __future__ import annotations

import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
TEXT = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
OFFICE = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"

# Deleted or moved-away text, field codes, the second copy of a text box and all
# property elements (a tab stop in w:pPr is not a tab character).
DOCX_SKIP = {W + name for name in (
    "del", "moveFrom", "delText", "delInstrText", "instrText", "pPr", "rPr",
    "sectPr", "tblPr", "tblGrid", "trPr", "tcPr", "sdtPr", "sdtEndPr")} | {MC + "Fallback"}
DOCX_TEXT = {W + "t", M + "t", A + "t"}
DOCX_BREAK = {W + "br", W + "cr"}
ODT_SKIP = {TEXT + "tracked-changes", OFFICE + "annotation", OFFICE + "annotation-end"}
PARTS = {".docx": ("word/document.xml", "DOCX"), ".odt": ("content.xml", "ODT")}


class OfficeTextError(Exception):
    """The file cannot be read as a .docx or .odt."""


def _parse(data: bytes) -> ET.Element:
    # Office parts never declare a DTD or entities; refusing them rules out entity
    # expansion wherever the declaration sits.
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise OfficeTextError("unexpected DTD in the document XML")
    try:
        return ET.fromstring(data)
    except ET.ParseError as exc:
        raise OfficeTextError(f"broken document XML: {exc}") from exc


def docx_text(data: bytes) -> str:
    """Current-view text of word/document.xml."""
    out: list[str] = []

    def walk(elem: ET.Element) -> None:
        tag = elem.tag
        if tag in DOCX_SKIP:
            return
        if tag in DOCX_TEXT:
            out.append(elem.text or "")
        elif tag in (W + "tab", W + "ptab"):
            out.append("\t")
        elif tag in DOCX_BREAK:
            out.append("\n")
        elif tag == W + "noBreakHyphen":
            out.append("-")
        for child in elem:
            walk(child)
        if tag == W + "p":
            out.append("\n")

    walk(_parse(data))
    return "".join(out)


def odt_text(data: bytes) -> str:
    """Current-view text of content.xml."""
    out: list[str] = []

    def walk(elem: ET.Element) -> None:
        tag = elem.tag
        if tag == TEXT + "s":
            count = elem.get(TEXT + "c", "1")
            out.append(" " * (min(int(count), 10000) if count.isascii() and count.isdigit() else 1))
        elif tag == TEXT + "tab":
            out.append("\t")
        elif tag == TEXT + "line-break":
            out.append("\n")
        elif elem.text:
            out.append(elem.text)
        for child in elem:
            if child.tag not in ODT_SKIP:
                walk(child)
            if child.tail:
                out.append(child.tail)
        if tag in (TEXT + "p", TEXT + "h"):
            out.append("\n")

    walk(_parse(data))
    return "".join(out)


def read_office_text(path: str | Path) -> tuple[str, str]:
    """Return (text, method) for a .docx or .odt file."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in PARTS:
        raise OfficeTextError(f"not a .docx or .odt file: {path}")
    part, kind = PARTS[suffix]
    try:
        with zipfile.ZipFile(path) as archive:
            data = archive.read(part)
    except (OSError, KeyError, zipfile.BadZipFile) as exc:
        raise OfficeTextError(f"cannot read {kind} {path}: {exc}") from exc
    try:
        text = docx_text(data) if suffix == ".docx" else odt_text(data)
    except RecursionError as exc:
        raise OfficeTextError(f"{kind} {path} is nested too deeply to read") from exc
    return text, f"{kind} XML, current view"


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__.strip().splitlines()[0], file=sys.stderr)
        print("usage: python office_text.py FILE.docx|FILE.odt", file=sys.stderr)
        return 2
    try:
        text, method = read_office_text(sys.argv[1])
    except OfficeTextError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(f"# {method}")
    print(text, end="" if text.endswith("\n") else "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
