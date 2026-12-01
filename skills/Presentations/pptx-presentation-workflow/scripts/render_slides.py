#!/usr/bin/env python3
"""Render a deck: PPTX -> PDF -> one PNG per slide, optionally a contact sheet.

Uses LibreOffice (soffice). On Windows without LibreOffice it tries PowerPoint
through COM (pywin32). Images through pdftoppm or PyMuPDF; contact sheet with Pillow.

Examples:
  python render_slides.py deck.pptx --out render
  python render_slides.py deck.pptx --out render --dpi 110 --slides 3-5,9
  python render_slides.py deck.pptx --out render --overview
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from output_paths import check_outputs

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

SOFFICE_CANDIDATES = [
    "soffice", "libreoffice",
    r"C:\Program Files\LibreOffice\program\soffice.exe",
    r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    "/Applications/LibreOffice.app/Contents/MacOS/soffice",
]


def find_soffice():
    for candidate in SOFFICE_CANDIDATES:
        path = shutil.which(candidate) or (candidate if os.path.isfile(candidate) else None)
        if path:
            return path
    return None


def pdf_with_libreoffice(soffice, deck, out):
    profile = tempfile.mkdtemp(prefix="lo_profile_")
    cmd = [soffice, f"-env:UserInstallation={Path(profile).as_uri()}", "--headless",
           "--convert-to", "pdf", "--outdir", str(out), str(deck)]
    try:
        subprocess.run(cmd, check=True, capture_output=True, timeout=600)
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    pdf = out / (deck.stem + ".pdf")
    return pdf if pdf.exists() else None


def pdf_with_powerpoint(deck, out):
    try:
        import win32com.client  # pywin32
    except ImportError:
        return None
    pdf = (out / (deck.stem + ".pdf")).resolve()
    app = win32com.client.Dispatch("PowerPoint.Application")
    pres = app.Presentations.Open(str(deck.resolve()), ReadOnly=True, WithWindow=False)
    try:
        pres.SaveAs(str(pdf), 32)  # 32 = ppSaveAsPDF
    finally:
        pres.Close()
    return pdf if pdf.exists() else None


def slide_selection(text):
    if not text:
        return None
    numbers = set()
    for part in text.split(","):
        if "-" in part:
            a, b = part.split("-")
            numbers.update(range(int(a), int(b) + 1))
        else:
            numbers.add(int(part))
    return numbers


def make_pngs(pdf, out, dpi, selection):
    prefix = out / "slide"
    if shutil.which("pdftoppm"):
        if selection:
            for n in sorted(selection):
                subprocess.run(["pdftoppm", "-png", "-r", str(dpi), "-f", str(n), "-l", str(n),
                                str(pdf), str(prefix)], check=True)
        else:
            subprocess.run(["pdftoppm", "-png", "-r", str(dpi), str(pdf), str(prefix)], check=True)
        return sorted(glob.glob(str(prefix) + "-*.png"))
    try:
        import fitz  # PyMuPDF
    except ImportError:
        print("Neither pdftoppm nor PyMuPDF is available; only the PDF was created.")
        return []
    files = []
    with fitz.open(str(pdf)) as doc:
        for i, page in enumerate(doc, 1):
            if selection and i not in selection:
                continue
            target = f"{prefix}-{i:02d}.png"
            page.get_pixmap(dpi=dpi).save(target)
            files.append(target)
    return files


def contact_sheet(pngs, target, columns=4, width=480):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("Pillow is missing; no contact sheet.")
        return None
    images = [Image.open(p).convert("RGB") for p in pngs]
    if not images:
        return None
    columns = min(columns, len(images))
    h = int(width * images[0].height / images[0].width)
    rows = (len(images) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * (width + 10) + 10, rows * (h + 34) + 10), "white")
    draw = ImageDraw.Draw(sheet)
    for i, (path, image) in enumerate(zip(pngs, images)):
        x = 10 + (i % columns) * (width + 10)
        y = 10 + (i // columns) * (h + 34)
        sheet.paste(image.resize((width, h)), (x, y + 22))
        draw.text((x, y + 4), Path(path).stem, fill="black")
    sheet.save(target)
    return target


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck")
    ap.add_argument("--out", default="render")
    ap.add_argument("--dpi", type=int, default=90)
    ap.add_argument("--slides", help="selection, for example 1,3-5")
    ap.add_argument("--overview", action="store_true", help="contact sheet of all rendered slides")
    args = ap.parse_args()

    deck, out = Path(args.deck), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(dir=out) as directory:
        stage = Path(directory)
        pdf = None
        soffice = find_soffice()
        if soffice:
            pdf = pdf_with_libreoffice(soffice, deck, stage)
        elif sys.platform == "win32":
            pdf = pdf_with_powerpoint(deck, stage)
        if not pdf:
            sys.exit("No renderer found (LibreOffice or PowerPoint). Check the deck in PowerPoint "
                     "or install LibreOffice.")
        pngs = [Path(p) for p in make_pngs(pdf, stage, args.dpi, slide_selection(args.slides))]
        outputs = [pdf, *pngs]
        if args.overview and pngs:
            sheet = contact_sheet(pngs, stage / "overview.png")
            if sheet:
                outputs.append(sheet)
        destinations = [out / path.name for path in outputs]
        check_outputs([deck], destinations)
        for source, target in zip(outputs, destinations):
            check_outputs([deck], [target])
            os.replace(source, target)
    print(f"PDF: {out / pdf.name}")
    print(f"{len(pngs)} slide images in {out}")
    if args.overview and (out / "overview.png") in destinations:
        print(f"Contact sheet: {out / 'overview.png'}")
    print("Note: LibreOffice renders some fonts and effects differently from PowerPoint; "
          "check fine details in PowerPoint when in doubt.")


if __name__ == "__main__":
    main()
