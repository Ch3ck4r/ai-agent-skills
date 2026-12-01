#!/usr/bin/env python3
"""Helpers for python-pptx: duplicate, move, delete and hide slides.

As a module:
    import sys; sys.path.insert(0, "<skill>/scripts")
    from pptx_helper import duplicate_slide, move_slide, delete_slide, hide_slide
    new, notes = duplicate_slide(prs, index)        # index 0-based; the copy goes right behind it

From the command line (slide numbers 1-based):
    python pptx_helper.py deck.pptx --duplicate 12 --save deck_v2.pptx
    python pptx_helper.py deck.pptx --move 12 3 --save deck_v2.pptx
    python pptx_helper.py deck.pptx --delete 5 --save deck_v2.pptx
    python pptx_helper.py deck.pptx --hide 12 --save deck_v2.pptx
Several options in one call run in the order duplicate -> move -> delete -> hide;
the numbers refer to the state after the previous step.

Duplicating shares pictures and media (as PowerPoint does) but copies charts,
OLE objects, SmartArt and tags as parts of their own, so that original and copy
stay independent. Comments are not copied.
"""
import argparse
import copy
import re
import sys

from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.opc.package import Part, XmlPart
from pptx.opc.packuri import PackURI
from pptx.oxml.ns import qn
from output_paths import check_outputs, save_deck

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# Relationships whose targets are shared (no copy needed)
_SHARED = {"image", "hdphoto", "media", "video", "audio", "slide"}
# Relationships that are not carried over when duplicating
_SKIP = {RT.SLIDE_LAYOUT, RT.NOTES_SLIDE, RT.COMMENTS}
_R_ATTRIBUTES = tuple(qn(f"r:{n}") for n in ("id", "embed", "link", "pict", "dm", "lo", "qs", "cs"))


def _kind(reltype):
    return reltype.rsplit("/", 1)[-1]


def _partname_template(partname):
    """'/ppt/charts/chart3.xml' -> '/ppt/charts/chart%d.xml' (also without a digit in the name)."""
    name = str(partname)
    if re.search(r"\d+(\.[^./]+)$", name):
        return re.sub(r"\d+(\.[^./]+)$", r"%d\1", name)
    return re.sub(r"(\.[^./]+)$", r"%d\1", name)


def _rewrite_rids(element, rid_map):
    for el in element.iter():
        for attr in _R_ATTRIBUTES:
            value = el.get(attr)
            if value is not None and value in rid_map:
                el.set(attr, rid_map[value])


def _free_partname(package, template, copies):
    """Next free part name; also counts copies that are not linked yet."""
    taken = {str(p.partname) for p in package.iter_parts()}
    taken |= {str(c.partname) for c in copies.values()}
    i = 1
    while template % i in taken:
        i += 1
    return PackURI(template % i)


def _copy_part(part, package, copies):
    """Copies a package part with its own relationships (media are shared)."""
    if part.partname in copies:
        return copies[part.partname]
    partname = _free_partname(package, _partname_template(part.partname), copies)
    is_xml = part.content_type.endswith("xml")
    if is_xml:
        new = XmlPart.load(partname, part.content_type, package, part.blob)
    else:
        new = Part.load(partname, part.content_type, package, part.blob)
    copies[part.partname] = new
    rid_map = {}
    for rid, rel in part.rels.items():
        if rel.is_external:
            rid_map[rid] = new.relate_to(rel.target_ref, rel.reltype, is_external=True)
        elif _kind(rel.reltype) in _SHARED:
            rid_map[rid] = new.relate_to(rel.target_part, rel.reltype)
        else:
            rid_map[rid] = new.relate_to(_copy_part(rel.target_part, package, copies), rel.reltype)
    if is_xml and rid_map:
        _rewrite_rids(new._element, rid_map)
    return new


def move_slide(prs, source, target):
    """Moves the slide at position `source` (0-based) to position `target`."""
    id_list = prs.slides._sldIdLst
    entries = list(id_list)
    el = entries[source]
    id_list.remove(el)
    id_list.insert(target, el)


def delete_slide(prs, index):
    """Removes the slide at position `index` (0-based) with its relationship.

    Then renumbers the remaining slide parts (slide1.xml ...), so that a slide added
    later in the same session does not get the part name of a remaining slide. If
    another slide still links to the removed one, the names stay as they are."""
    id_list = prs.slides._sldIdLst
    sld_id = list(id_list)[index]
    removed = prs.part.related_part(sld_id.rId)
    prs.part.drop_rel(sld_id.rId)
    id_list.remove(sld_id)
    if all(part is not removed for part in prs.part.package.iter_parts()):
        prs.part.rename_slide_parts([s.rId for s in id_list])


def hide_slide(slide, hide=True):
    """Hides a slide in the slide show (or shows it again)."""
    if hide:
        slide._element.set("show", "0")
    elif "show" in slide._element.attrib:
        del slide._element.attrib["show"]


def remove_shape(shape):
    """Removes a shape (also inside a group)."""
    el = shape._element
    el.getparent().remove(el)


def layout_by_name(prs, name):
    """Finds a layout by name across all masters."""
    for master in prs.slide_masters:
        for layout in master.slide_layouts:
            if layout.name == name:
                return layout
    names = [l.name for m in prs.slide_masters for l in m.slide_layouts]
    raise KeyError(f"Layout '{name}' not found. Available: {names}")


def duplicate_slide(prs, index, position=None, speaker_notes=True):
    """Duplicates the slide `index` (0-based) and puts the copy at `position`
    (default: right behind the original). Returns (new_slide, notes)."""
    source = prs.slides[index]
    package = prs.part.package
    new = prs.slides.add_slide(source.slide_layout)
    notes = []

    # Carry over relationships
    rid_map, copies = {}, {}
    for rid, rel in source.part.rels.items():
        if rel.reltype in _SKIP:
            if rel.reltype == RT.COMMENTS:
                notes.append("Comments of the original slide were not copied.")
            continue
        if rel.is_external:
            rid_map[rid] = new.part.relate_to(rel.target_ref, rel.reltype, is_external=True)
        elif _kind(rel.reltype) in _SHARED:
            rid_map[rid] = new.part.relate_to(rel.target_part, rel.reltype)
        else:
            part_copy = _copy_part(rel.target_part, package, copies)
            rid_map[rid] = new.part.relate_to(part_copy, rel.reltype)
            if _kind(rel.reltype) in ("chart", "oleObject", "package"):
                notes.append(f"{_kind(rel.reltype)} created as a copy of its own ({part_copy.partname}); check it briefly in PowerPoint.")

    # Carry over the slide content
    q_sld, n_sld = source._element, new._element
    for attr in ("show", "showMasterSp", "showMasterPhAnim"):
        if attr in q_sld.attrib:
            n_sld.set(attr, q_sld.get(attr))
    q_csld, n_csld = q_sld.find(qn("p:cSld")), n_sld.find(qn("p:cSld"))
    if q_csld.get("name"):
        n_csld.set("name", q_csld.get("name"))
    n_tree = n_csld.find(qn("p:spTree"))
    for el in list(n_tree):
        if el.tag not in (qn("p:nvGrpSpPr"), qn("p:grpSpPr")):
            n_tree.remove(el)
    for el in q_csld.find(qn("p:spTree")):
        if el.tag not in (qn("p:nvGrpSpPr"), qn("p:grpSpPr")):
            n_tree.append(copy.deepcopy(el))
    bg = q_csld.find(qn("p:bg"))
    if bg is not None:
        n_csld.insert(0, copy.deepcopy(bg))
    for tag in ("p:custDataLst", "p:controls", "p:extLst"):
        el = q_csld.find(qn(tag))
        if el is not None:
            n_csld.append(copy.deepcopy(el))
    for tag in ("p:transition", "p:timing", "p:extLst"):
        el = q_sld.find(qn(tag))
        if el is not None:
            n_sld.append(copy.deepcopy(el))
    _rewrite_rids(n_sld, rid_map)

    # Speaker notes (text only)
    if speaker_notes and source.has_notes_slide:
        text = source.notes_slide.notes_text_frame.text if source.notes_slide.notes_text_frame else ""
        if text.strip():
            new.notes_slide.notes_text_frame.text = text

    move_slide(prs, len(prs.slides) - 1, index + 1 if position is None else position)
    return new, notes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--duplicate", type=int, metavar="NO", help="duplicate slide NO (the copy goes right behind it)")
    ap.add_argument("--move", type=int, nargs=2, metavar=("FROM", "TO"))
    ap.add_argument("--delete", type=int, metavar="NO")
    ap.add_argument("--hide", type=int, metavar="NO")
    ap.add_argument("--save", required=True, metavar="TARGET.pptx", help="new file (the original stays unchanged)")
    args = ap.parse_args()

    check_outputs([args.file], [args.save])
    prs = Presentation(args.file)
    if args.duplicate:
        _, notes = duplicate_slide(prs, args.duplicate - 1)
        print(f"Slide {args.duplicate} duplicated -> new slide {args.duplicate + 1}")
        for n in notes:
            print("  Note:", n)
    if args.move:
        move_slide(prs, args.move[0] - 1, args.move[1] - 1)
        print(f"Slide {args.move[0]} moved to position {args.move[1]}")
    if args.delete:
        delete_slide(prs, args.delete - 1)
        print(f"Slide {args.delete} deleted")
    if args.hide:
        hide_slide(prs.slides[args.hide - 1])
        print(f"Slide {args.hide} hidden")
    save_deck(prs, args.save, [args.file])
    print(f"Saved: {args.save}")


if __name__ == "__main__":
    main()
