#!/usr/bin/env python3
"""Read the user's feedback from a deck.

Lists the PowerPoint comments per slide: classic comments (ppt/comments/commentN.xml)
and modern comments from PowerPoint 365 (ppt/comments/modernComment_*.xml), each with
author, date, status and replies; for anchored modern comments also the shape they
belong to. With --compare it also shows what the user changed compared with the
delivered version: text, speaker notes, new, removed or moved shapes, slides hidden
or shown, new, deleted or reordered slides. Slides are matched by their slide ID;
formatting is not compared (render for that).

Examples:
  python feedback.py deck_v0_4.pptx                              # Markdown list
  python feedback.py deck_v0_4.pptx --json                       # JSON
  python feedback.py deck_v0_4.pptx --compare delivered_v0_4.pptx
  python feedback.py deck_v0_4.pptx --remove base_v0_5.pptx      # copy without comments
"""
import argparse
import difflib
import json
import os
import sys

from lxml import etree
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_P15 = "http://schemas.microsoft.com/office/powerpoint/2012/main"
NS_P188 = "http://schemas.microsoft.com/office/powerpoint/2018/8/main"

RT_COMMENTS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments"
RT_COMMENTS_MODERN = "http://schemas.microsoft.com/office/2018/10/relationships/comments"
RT_AUTHORS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/commentAuthors"
RT_AUTHORS_MODERN = "http://schemas.microsoft.com/office/2018/10/relationships/authors"
COMMENT_TYPES = (RT_COMMENTS, RT_COMMENTS_MODERN)

STATUS = {None: "open", "": "open", "active": "open", "resolved": "resolved", "closed": "closed"}


def q(ns, name):
    return f"{{{ns}}}{name}"


def xml(part):
    return etree.fromstring(part.blob)


def all_shapes(shapes):
    """All shapes including groups and their contents."""
    for shape in shapes:
        yield shape
        try:
            group = shape.shape_type == MSO_SHAPE_TYPE.GROUP
        except Exception:
            group = False
        if group:
            yield from all_shapes(shape.shapes)


def slide_title(slide):
    try:
        if slide.shapes.title is not None and slide.shapes.title.text.strip():
            return " ".join(slide.shapes.title.text.split())
    except Exception:
        pass
    return ""


def is_hidden(slide):
    return slide._element.get("show") == "0"


def short_date(value):
    """'2026-11-30T14:05:12.345' -> '2026-11-30 14:05'."""
    if not value:
        return ""
    try:
        day, time = value.split("T", 1)
        year, month, dd = day.split("-")
        return f"{year}-{month}-{dd} {time[:5]}"
    except ValueError:
        return value


def paragraph_text(txbody):
    if txbody is None:
        return ""
    paragraphs = ["".join(t.text or "" for t in p.iter(q(NS_A, "t"))) for p in txbody.iter(q(NS_A, "p"))]
    return "\n".join(paragraphs).strip()


# --------------------------------------------------------------------------- Comments

def authors(prs):
    names = {}
    for rel in prs.part.rels.values():
        if rel.is_external:
            continue
        if rel.reltype == RT_AUTHORS:
            for a in xml(rel.target_part).iter(q(NS_P, "cmAuthor")):
                names[("classic", a.get("id"))] = a.get("name") or a.get("initials") or "?"
        elif rel.reltype == RT_AUTHORS_MODERN:
            for a in xml(rel.target_part).iter(q(NS_P188, "author")):
                names[("modern", a.get("id"))] = a.get("name") or a.get("initials") or "?"
    return names


def classic_comments(part, names):
    every = []
    for cm in xml(part).iter(q(NS_P, "cm")):
        text = cm.find(q(NS_P, "text"))
        parent = next(cm.iter(q(NS_P15, "parentCm")), None)
        every.append({
            "kind": "classic",
            "id": f"{cm.get('authorId')}/{cm.get('idx')}",
            "author": names.get(("classic", cm.get("authorId")), f"Author {cm.get('authorId')}"),
            "date": cm.get("dt") or "",
            "status": "open",  # classic comments have no resolved status
            "text": (text.text or "").strip() if text is not None else "",
            "anchor": "",
            "reply_to": f"{parent.get('authorId')}/{parent.get('idx')}" if parent is not None else None,
            "replies": [],
        })
    by_id = {c["id"]: c for c in every}
    top = []
    for c in every:
        target = by_id.get(c["reply_to"]) if c["reply_to"] else None
        if target is not None and target is not c:
            target["replies"].append({"author": c["author"], "date": c["date"], "text": c["text"]})
        else:
            top.append(c)
    for c in top:
        c.pop("reply_to", None)
    return top


def modern_comments(part, names, shape_names):
    every = []
    for cm in xml(part).iter(q(NS_P188, "cm")):
        anchor = ""
        for el in cm.iter():
            if isinstance(el.tag, str) and el.tag.endswith("}spMk") and el.get("id"):
                anchor = shape_names.get(el.get("id"), f"Shape {el.get('id')}")
                break
        replies = []
        reply_list = cm.find(q(NS_P188, "replyLst"))
        if reply_list is not None:
            for r in reply_list.findall(q(NS_P188, "reply")):
                replies.append({
                    "author": names.get(("modern", r.get("authorId")), "?"),
                    "date": r.get("created") or "",
                    "text": paragraph_text(r.find(q(NS_P188, "txBody"))),
                })
        every.append({
            "kind": "modern",
            "id": cm.get("id") or "",
            "author": names.get(("modern", cm.get("authorId")), "?"),
            "date": cm.get("created") or "",
            "status": STATUS.get(cm.get("status"), cm.get("status")),
            "text": paragraph_text(cm.find(q(NS_P188, "txBody"))),
            "anchor": anchor,
            "replies": replies,
        })
    return every


def read_comments(prs):
    names = authors(prs)
    result = []
    for number, slide in enumerate(prs.slides, 1):
        shape_names = {str(s.shape_id): s.name for s in all_shapes(slide.shapes)}
        comments = []
        for rel in slide.part.rels.values():
            if rel.is_external:
                continue
            if rel.reltype == RT_COMMENTS:
                comments += classic_comments(rel.target_part, names)
            elif rel.reltype == RT_COMMENTS_MODERN:
                comments += modern_comments(rel.target_part, names, shape_names)
        if comments:
            comments.sort(key=lambda c: c["date"])
            result.append({"slide": number, "title": slide_title(slide), "hidden": is_hidden(slide),
                           "comments": comments})
    return result


def remove_comments(prs):
    """Removes all comments (classic and modern) from the loaded presentation."""
    removed = 0
    for slide in prs.slides:
        for el in list(slide._element.iter(q(NS_P188, "commentRel"))):
            ext = el.getparent()
            ext.remove(el)
            if ext.tag == q(NS_P, "ext") and len(ext) == 0:
                ext_list = ext.getparent()
                ext_list.remove(ext)
                if ext_list.tag == q(NS_P, "extLst") and len(ext_list) == 0:
                    ext_list.getparent().remove(ext_list)
        for rid, rel in list(slide.part.rels.items()):
            if not rel.is_external and rel.reltype in COMMENT_TYPES:
                if rel.reltype == RT_COMMENTS:
                    removed += len(classic_comments(rel.target_part, {}))
                else:
                    removed += len(modern_comments(rel.target_part, {}, {}))
                slide.part.drop_rel(rid)
    return removed


# --------------------------------------------------------------------------- Comparison

def shape_texts(shapes):
    for shape in shapes:
        try:
            group = shape.shape_type == MSO_SHAPE_TYPE.GROUP
        except Exception:
            group = False
        if group:
            yield from shape_texts(shape.shapes)
            continue
        if getattr(shape, "has_text_frame", False):
            for paragraph in shape.text_frame.paragraphs:
                text = " ".join(paragraph.text.split())
                if text:
                    yield text
        if getattr(shape, "has_table", False):
            for row in shape.table.rows:
                cells = [" ".join(cell.text.split()) for cell in row.cells]
                if any(cells):
                    yield " | ".join(cells)


def deck_snapshot(prs):
    data, order = {}, []
    for number, slide in enumerate(prs.slides, 1):
        note = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame is not None:
            note = slide.notes_slide.notes_text_frame.text.strip()
        geometry = {s.shape_id: (s.name, s.left, s.top, s.width, s.height) for s in all_shapes(slide.shapes)}
        data[slide.slide_id] = {"number": number, "title": slide_title(slide), "texts": list(shape_texts(slide.shapes)),
                                "note": note, "shapes": geometry, "hidden": is_hidden(slide)}
        order.append(slide.slide_id)
    return data, order


def line_diff(old, new, prefix=""):
    return [f"{z[:2]}{prefix}{z[2:]}" for z in difflib.ndiff(old, new) if z[:2] in ("- ", "+ ")]


def compare(delivered, user):
    old, old_order = deck_snapshot(delivered)
    new, new_order = deck_snapshot(user)
    # Slide IDs can be reused after a deletion: the same ID with another title and
    # hardly any shared text counts as a deleted plus a new slide, not as a change.
    replaced = set()
    for sid in set(old) & set(new):
        a, n = old[sid], new[sid]
        similar = difflib.SequenceMatcher(None, "\n".join(a["texts"]), "\n".join(n["texts"])).ratio()
        if a["title"] != n["title"] and similar < 0.3:
            replaced.add(sid)
    findings = []
    for sid in new_order:
        if sid not in old or sid in replaced:
            findings.append({"slide": new[sid]["number"], "title": new[sid]["title"], "kind": "new",
                             "text": line_diff([], new[sid]["texts"]), "shapes": []})
    for sid in old_order:
        if sid not in new or sid in replaced:
            findings.append({"slide": old[sid]["number"], "title": old[sid]["title"], "kind": "deleted",
                             "text": [], "shapes": []})
    shared_old = [s for s in old_order if s in new and s not in replaced]
    shared_new = [s for s in new_order if s in old and s not in replaced]
    for sid in shared_new:
        a, n = old[sid], new[sid]
        text = line_diff(a["texts"], n["texts"])
        text += line_diff(a["note"].splitlines(), n["note"].splitlines(), "[Note] ")
        info = []
        added = sorted(set(n["shapes"]) - set(a["shapes"]))
        gone = sorted(set(a["shapes"]) - set(n["shapes"]))
        moved = sorted(i for i in set(a["shapes"]) & set(n["shapes"]) if a["shapes"][i][1:] != n["shapes"][i][1:])
        if added:
            info.append("new shape: " + ", ".join(n["shapes"][i][0] for i in added))
        if gone:
            info.append("removed shape: " + ", ".join(a["shapes"][i][0] for i in gone))
        if moved:
            info.append("moved or resized: " + ", ".join(n["shapes"][i][0] for i in moved))
        if a["hidden"] != n["hidden"]:
            info.append("now hidden" if n["hidden"] else "now shown")
        if text or info:
            findings.append({"slide": n["number"], "title": n["title"], "kind": "changed", "text": text, "shapes": info})
    findings.sort(key=lambda f: (f["kind"] == "deleted", f["slide"]))
    return {"changes": findings, "order_changed": shared_old != shared_new}


# --------------------------------------------------------------------------- Output

def markdown(file, comments, comparison, compare_file):
    lines = [f"# Feedback in {os.path.basename(file)}", ""]
    count = sum(len(s["comments"]) for s in comments)
    if count:
        still_open = sum(1 for s in comments for c in s["comments"] if c["status"] == "open")
        lines += [f"{count} comments on {len(comments)} slides, {still_open} of them open.", ""]
        for s in comments:
            title = f" – {s['title']}" if s["title"] else ""
            extra = " (hidden)" if s["hidden"] else ""
            lines.append(f"## Slide {s['slide']}{title}{extra}")
            for c in s["comments"]:
                head = [c["status"], c["author"], short_date(c["date"])]
                if c["anchor"]:
                    head.append(f"on “{c['anchor']}”")
                lines.append(f"- [{' · '.join(x for x in head if x)}] {c['text'].replace(chr(10), ' / ')}")
                for r in c["replies"]:
                    lines.append(f"  - Reply {r['author']} · {short_date(r['date'])}: {r['text'].replace(chr(10), ' / ')}")
            lines.append("")
    else:
        lines += ["No comments found.", ""]
    if comparison is not None:
        lines.append(f"## Own changes compared with {os.path.basename(compare_file)}")
        if comparison["order_changed"]:
            lines.append("- Slide order changed")
        if not comparison["changes"] and not comparison["order_changed"]:
            lines.append("No changes to text, notes, shapes or slides.")
        for f in comparison["changes"]:
            title = f" – {f['title']}" if f["title"] else ""
            origin = " (number in the delivered version)" if f["kind"] == "deleted" else ""
            lines.append(f"- Slide {f['slide']}{origin}{title}: {f['kind']}")
            lines += [f"  {z}" for z in f["text"]]
            lines += [f"  · {z}" for z in f["shapes"]]
        lines += ["", "Compared: text, notes and shape geometry; check formatting in the rendering."]
    return "\n".join(lines)


def main():
    from output_paths import check_outputs, save_deck
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="the user's version, i.e. the file with their comments")
    ap.add_argument("--compare", metavar="DELIVERED.pptx", help="delivered version; shows the user's own changes")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--remove", metavar="TARGET.pptx", help="write a copy without comments; the original stays unchanged")
    args = ap.parse_args()
    inputs = [args.file, args.compare]
    check_outputs(inputs, [args.remove])

    prs = Presentation(args.file)
    comments = read_comments(prs)
    comparison = compare(Presentation(args.compare), prs) if args.compare else None

    if args.json:
        data = {"comments": comments}
        if comparison is not None:
            data.update(comparison)
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(markdown(args.file, comments, comparison, args.compare))

    if args.remove:
        copy_ = Presentation(args.file)
        count = remove_comments(copy_)
        save_deck(copy_, args.remove, inputs)
        print(f"\n{count} comments with their replies removed, saved as {args.remove}")


if __name__ == "__main__":
    main()
