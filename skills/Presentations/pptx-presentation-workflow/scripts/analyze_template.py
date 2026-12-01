#!/usr/bin/env python3
"""Analyze a template or deck and prepare it for python-pptx.

Prints slide size, layouts with placeholders (idx, type, name), theme colors and
fonts. Also opens .potx/.potm, which python-pptx otherwise rejects.

Examples:
  python analyze_template.py "Template.potx"                  # analysis only
  python analyze_template.py "Template.potx" --empty new.pptx # empty deck without sample slides
  python analyze_template.py "Template.potx" --pptx copy.pptx # .pptx copy including the sample slides
  python analyze_template.py deck.pptx --json                 # machine-readable
"""
import argparse
import io
import json
import sys
import zipfile

from lxml import etree
from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from output_paths import check_outputs, save_deck

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

TEMPLATE_CT = b"application/vnd.openxmlformats-officedocument.presentationml.template.main+xml"
TEMPLATE_MACRO_CT = b"application/vnd.ms-powerpoint.template.macroEnabled.main+xml"
PRESENTATION_CT = b"application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
EMU_PER_INCH = 914400


def as_pptx_bytes(path):
    """Reads .pptx/.potx/.potm and returns bytes that python-pptx can open."""
    out = io.BytesIO()
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "[Content_Types].xml":
                data = data.replace(TEMPLATE_CT, PRESENTATION_CT).replace(TEMPLATE_MACRO_CT, PRESENTATION_CT)
            zout.writestr(item, data)
    out.seek(0)
    return out


def theme_info(master):
    try:
        theme_part = master.part.part_related_by(RT.THEME)
    except KeyError:
        return {}, {}
    root = etree.fromstring(theme_part.blob)
    ns = {"a": A_NS}
    colors = {}
    scheme = root.find(".//a:clrScheme", ns)
    if scheme is not None:
        for el in scheme:
            tag = etree.QName(el).localname
            value = None
            srgb = el.find("a:srgbClr", ns)
            sysc = el.find("a:sysClr", ns)
            if srgb is not None:
                value = "#" + srgb.get("val")
            elif sysc is not None:
                value = "#" + (sysc.get("lastClr") or "??????")
            colors[tag] = value
    fonts = {}
    major = root.find(".//a:majorFont/a:latin", ns)
    minor = root.find(".//a:minorFont/a:latin", ns)
    if major is not None:
        fonts["Headings (major)"] = major.get("typeface")
    if minor is not None:
        fonts["Body (minor)"] = minor.get("typeface")
    return colors, fonts


def placeholder_list(layout):
    entries = []
    for ph in layout.placeholders:
        pf = ph.placeholder_format
        kind = str(pf.type).split(".")[-1].split(" ")[0]
        entries.append({"idx": pf.idx, "type": kind, "name": ph.name})
    return entries


def analyze(prs):
    info = {
        "slide_width_in": round(prs.slide_width / EMU_PER_INCH, 3),
        "slide_height_in": round(prs.slide_height / EMU_PER_INCH, 3),
        "slide_count": len(prs.slides),
        "masters": [],
    }
    for mi, master in enumerate(prs.slide_masters):
        colors, fonts = theme_info(master)
        info["masters"].append({
            "index": mi,
            "theme_colors": colors,
            "fonts": fonts,
            "layouts": [
                {"index": li, "name": layout.name, "placeholders": placeholder_list(layout)}
                for li, layout in enumerate(master.slide_layouts)
            ],
        })
    return info


def remove_all_slides(prs):
    sld_id_lst = prs.slides._sldIdLst
    for sld_id in list(sld_id_lst):
        prs.part.drop_rel(sld_id.rId)
        sld_id_lst.remove(sld_id)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help=".pptx, .potx or .potm")
    ap.add_argument("--empty", metavar="TARGET.pptx", help="write an empty .pptx (all slides removed)")
    ap.add_argument("--pptx", metavar="TARGET.pptx", help="write a .pptx copy including the existing slides")
    ap.add_argument("--json", action="store_true", help="print the analysis as JSON")
    args = ap.parse_args()
    check_outputs([args.file], [args.empty, args.pptx])

    prs = Presentation(as_pptx_bytes(args.file))
    info = analyze(prs)

    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        print(f"File: {args.file}")
        print(f"Slide size: {info['slide_width_in']} × {info['slide_height_in']} in | Slides: {info['slide_count']} | Masters: {len(info['masters'])}")
        for m in info["masters"]:
            print(f"\n== Master {m['index']}")
            if m["fonts"]:
                print("Fonts: " + "; ".join(f"{k}: {v}" for k, v in m["fonts"].items()))
            if m["theme_colors"]:
                print("Theme colors: " + ", ".join(f"{k} {v}" for k, v in m["theme_colors"].items()))
            print("Layouts:")
            for layout in m["layouts"]:
                ph = ", ".join(f"{p['idx']}:{p['type']}" for p in layout["placeholders"]) or "–"
                print(f"  [{layout['index']:>2}] {layout['name']}  →  {ph}")

    if args.pptx:
        prs_copy = Presentation(as_pptx_bytes(args.file))
        save_deck(prs_copy, args.pptx, [args.file, args.empty])
        print(f"\n.pptx copy written: {args.pptx}")
    if args.empty:
        prs_empty = Presentation(as_pptx_bytes(args.file))
        count = len(prs_empty.slides)
        remove_all_slides(prs_empty)
        save_deck(prs_empty, args.empty, [args.file, args.pptx])
        print(f"\nEmpty deck written: {args.empty} ({count} sample slides removed)")


if __name__ == "__main__":
    main()
