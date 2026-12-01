#!/usr/bin/env python3
"""Read working notes (yellow boxes) and speaker notes from a deck.

Working note = shape with a solid RGB fill in one of the note colors
(default #FFC000), not rotated, with text. Rotated stamps ("To be discussed")
and shapes with a theme color do not count as notes.

Examples:
  python working_notes.py deck.pptx                      # Markdown list
  python working_notes.py deck.pptx --json               # JSON
  python working_notes.py deck.pptx --color FFC000 --color FFFF00
  python working_notes.py deck.pptx --remove cleaned.pptx   # copy without note boxes
"""
import argparse
import json
import sys

from pptx import Presentation
from pptx.enum.dml import MSO_COLOR_TYPE, MSO_FILL_TYPE
from pptx.enum.shapes import MSO_SHAPE_TYPE

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def all_shapes(shapes):
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from all_shapes(shape.shapes)
        else:
            yield shape


def is_note(shape, colors):
    if not getattr(shape, "has_text_frame", False) or not shape.text_frame.text.strip():
        return False
    try:
        if shape.fill.type != MSO_FILL_TYPE.SOLID:
            return False
        if shape.fill.fore_color.type != MSO_COLOR_TYPE.RGB:
            return False
        color = str(shape.fill.fore_color.rgb).upper()
    except Exception:
        return False
    rotation = (getattr(shape, "rotation", 0.0) or 0.0) % 360
    not_rotated = rotation < 1 or rotation > 359
    return color in colors and not_rotated


def slide_title(slide):
    try:
        if slide.shapes.title is not None and slide.shapes.title.text.strip():
            return slide.shapes.title.text.strip().replace("\n", " ")
    except Exception:
        pass
    return ""


def read_notes(prs, colors):
    result = []
    for number, slide in enumerate(prs.slides, 1):
        notes = []
        for shape in all_shapes(slide.shapes):
            if is_note(shape, colors):
                notes.append({"shape_id": shape.shape_id, "name": shape.name,
                              "text": shape.text_frame.text.strip()})
        speaker = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame is not None:
            speaker = slide.notes_slide.notes_text_frame.text.strip()
        if notes or speaker:
            result.append({"slide": number, "title": slide_title(slide),
                           "working_notes": notes, "speaker_notes": speaker})
    return result


def remove_notes(prs, colors):
    removed = []
    for number, slide in enumerate(prs.slides, 1):
        for shape in list(all_shapes(slide.shapes)):
            if is_note(shape, colors):
                removed.append((number, shape.text_frame.text.strip().replace("\n", " / ")[:80]))
                el = shape._element
                el.getparent().remove(el)
    return removed


def main():
    from output_paths import check_outputs, save_deck
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--color", action="append", help="note color as hex without # (repeatable), default FFC000")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--remove", metavar="TARGET.pptx", help="write a copy without note boxes (only after approval)")
    args = ap.parse_args()
    colors = {c.upper().lstrip("#") for c in (args.color or ["FFC000"])}
    check_outputs([args.file], [args.remove])

    prs = Presentation(args.file)
    data = read_notes(prs, colors)

    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        count = sum(len(d["working_notes"]) for d in data)
        slides = sum(1 for d in data if d["working_notes"])
        print(f"# Working notes in {args.file}\n")
        print(f"{count} note boxes on {slides} slides (colors: {', '.join(sorted(colors))}).\n")
        for d in data:
            title = f" – {d['title']}" if d["title"] else ""
            print(f"## Slide {d['slide']}{title}")
            for n in d["working_notes"]:
                text = n["text"].replace("\n", " / ")
                print(f"- [Note, id {n['shape_id']}] {text}")
            if d["speaker_notes"]:
                print(f"- [Speaker notes] {d['speaker_notes'].replace(chr(10), ' / ')}")
            print()

    if args.remove:
        prs2 = Presentation(args.file)
        removed = remove_notes(prs2, colors)
        save_deck(prs2, args.remove, [args.file])
        print(f"{len(removed)} note boxes removed, saved as {args.remove}")
        for number, text in removed:
            print(f"  Slide {number}: {text}")


if __name__ == "__main__":
    main()
