#!/usr/bin/env python3
"""Tests for scripts/longform_scan.py on synthetic Markdown and .docx input.

Run: python evals/test_longform_scan.py
"""
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import longform_scan as ls  # noqa: E402

MD = """# 2 Background

Section 3 describes the mounting method. Organizational choices affect the shelf layout (Larch, 2031). Moreover, decision-making about dry storage takes time. In summary, rollers need room.

## 2.1 Risks

Organisational changes moved the drying rack (Hem & Wick, 2032). Furthermore, the decision making log has a blank page. Moreover, it is important to note that ink dries slowly. In summary, the ink thickens.

## 2.2 Mechanisms

Two shelves tilt in opposite directions. Additionally, organizations standardize shelf heights. Moreover, printers standardise frame widths. In summary, frames differ.

## 2.3 Gaps

This is not just a narrow shelf, but a long one. Furthermore, the CRA drawer holds an adjustable ink arm (AIA). In summary, the drawer sticks.
"""


def w(tag, inner="", attrs=""):
    return f"<w:{tag}{attrs}>{inner}</w:{tag}>"


def para(text, style=None, extra=""):
    ppr = w("pPr", f'<w:pStyle w:val="{style}"/>') if style else ""
    return w("p", ppr + w("r", w("t", text, ' xml:space="preserve"')) + extra)


def make_docx(path: Path):
    body = "".join([
        para("1 Introduction", "Heading1"),
        para("Governance keeps the ", extra=w("del", w("r", w("delText", "DELETED "))) +
             w("ins", w("r", w("t", "INSERTED ", ' xml:space="preserve"'))) + w("r", w("t", "text."))),
        w("tbl", w("tr", w("tc", para("TABLECELL")))),
        para("2 Method", "berschrift1"),
        para("We searched three databases."),
    ])
    doc = ('<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://schemas.openxmlformats.org/'
           f'wordprocessingml/2006/main"><w:body>{body}</w:body></w:document>')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", doc)


CASES = []


def case(fn):
    CASES.append(fn)
    return fn


with tempfile.TemporaryDirectory() as tmp:
    md = Path(tmp, "chapter.md")
    md.write_text(MD, encoding="utf-8")
    R = ls.scan(ls.read_text(md), "en", [["dry storage", "dry-storage", "storage for drying"]])
    dx = Path(tmp, "chapter.docx")
    make_docx(dx)
    D = ls.read_docx(dx)


@case
def markdown_sections_found():
    assert R["sections"] == 4, R["sections"]


@case
def summary_closers_flagged():
    assert len(R["closers_summary"]) == 4 and any("summary formula" in f for f in R["flags"]), R["flags"]


@case
def roadmap_listed_not_flagged():
    assert any("Section 3 describes" in s["sentence"] for s in R["signposting_listed"])
    assert not any("Section 3" in t["match"] for t in R["tells"])


@case
def transition_share_flagged():
    assert R["transitions"]["opening_with_transition"] >= 6 and any("transition" in f for f in R["flags"]), R["transitions"]


@case
def strong_tells_located():
    matches = " | ".join(t["match"].lower() for t in R["tells"])
    assert "not just" in matches and "important to note" in matches, matches


@case
def spelling_variants_reported():
    pairs = " ".join(v["pair"] for v in R["spelling_variants"])
    assert "organization" in pairs and "standardiz/s" in pairs.replace("z/s", "z/s"), R["spelling_variants"]


@case
def hyphenation_variant_reported():
    assert any(v["forms"][0] == "decision-making" and v["counts"][1] >= 1 for v in R["hyphenation_variants"]), R["hyphenation_variants"]


@case
def acronym_never_defined_reported():
    status = {a["acronym"]: a["status"] for a in R["acronyms"]}
    assert status.get("CRA") == "never defined in parentheses" and "AIA" not in status, status


@case
def docx_tracked_deletion_ignored_insertion_kept():
    text = " ".join(p for s in D for p in s["paragraphs"])
    assert "DELETED" not in text and "INSERTED" in text, text


@case
def docx_table_skipped_headings_split():
    text = " ".join(p for s in D for p in s["paragraphs"])
    assert "TABLECELL" not in text and [s["title"] for s in D] == ["1 Introduction", "2 Method"], D


@case
def german_abbreviations_do_not_split_sentences():
    s = ls.sentences("Vgl. Art. 26 Abs. 1 KI-VO, z. B. für Betreiber. Das gilt ab 2026.")
    assert len(s) == 2, s


# --- Regressions for the Codex review of 11.09.2026 (B17, SP06-SP08) ---

def make_docx2(path: Path):
    """Custom style based on Heading1, plus a Subtitle that must not become a section."""
    styles = ('<?xml version="1.0"?><w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
              + w("style", '<w:basedOn w:val="Heading1"/>', ' w:type="paragraph" w:styleId="MyChapter"')
              + w("style", '<w:pPr><w:outlineLvl w:val="0"/></w:pPr>', ' w:type="paragraph" w:styleId="Heading1"')
              + w("style", "", ' w:type="paragraph" w:styleId="Subtitle"')
              + "</w:styles>")
    body = "".join([para("A subtitle", "Subtitle"), para("Chapter one", "MyChapter"), para("Body of one."),
                    para("Chapter two", "MyChapter"), para("Body of two.")])
    doc = ('<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://schemas.openxmlformats.org/'
           f'wordprocessingml/2006/main"><w:body>{body}</w:body></w:document>')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", doc)
        z.writestr("word/styles.xml", styles)


with tempfile.TemporaryDirectory() as tmp2:
    dx2 = Path(tmp2, "styles.docx")
    make_docx2(dx2)
    D2 = ls.read_docx(dx2)
    COV_DOCX = dict(ls.COVERAGE)
    md2 = Path(tmp2, "code.md")
    md2.write_text("# Real heading\n\nProse one.\n\n```\n# not a heading\nMoreover, code.\n```\n\n"
                   "| a | b |\n|---|---|\n| Moreover | x |\n\n[^1]: Moreover, a note.\n\nProse two.\n",
                   encoding="utf-8")
    S2 = ls.read_text(md2)
    COV_MD = dict(ls.COVERAGE)
    R2 = ls.scan(S2, "en", [])


@case
def docx_inherited_heading_style_is_a_section():
    titles = [s["title"] for s in D2 if s["title"] != "(before first heading)"]
    assert titles == ["Chapter one", "Chapter two"], [s["title"] for s in D2]


@case
def docx_subtitle_is_prose_not_a_section():
    assert "A subtitle" not in [s["title"] for s in D2], D2
    assert "A subtitle" in [p for s in D2 for p in s["paragraphs"]], D2


@case
def docx_coverage_names_what_was_skipped():
    assert "footnotes" in COV_DOCX.get("skipped", "") and COV_DOCX.get("format") == "docx", COV_DOCX


@case
def markdown_code_block_is_not_a_section():
    assert [s["title"] for s in S2] == ["Real heading"], [s["title"] for s in S2]


@case
def markdown_code_table_footnote_not_scanned():
    text = " ".join(p for s in S2 for p in s["paragraphs"])
    assert "not a heading" not in text and "Moreover, code" not in text and "Moreover, a note" not in text, text
    assert R2["transitions"]["opening_with_transition"] == 0, R2["transitions"]


@case
def markdown_coverage_counts_skipped_lines():
    assert "code lines" in COV_MD.get("skipped", ""), COV_MD


@case
def terminal_abbreviation_splits_the_sentence():
    assert len(ls.sentences("We followed Smith et al. Moreover, we checked the evidence.")) == 2


@case
def inline_abbreviations_still_do_not_split():
    assert len(ls.sentences("Vgl. Art. 26 Abs. 1 KI-VO, z. B. für Betreiber. Das gilt ab 2026.")) == 2


def read_markdown_fixture(text):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp, "fixture.md")
        path.write_text(text, encoding="utf-8")
        sections = ls.read_text(path)
        return sections, ls.scan(sections, "en", [])


@case
def long_code_fence_does_not_close_on_shorter_fence():
    secs, report = read_markdown_fixture("# Real\n\nProse.\n\n````text\n```\n# Fake\nIn today's world, experts agree.\n```\n````\n\nFinal prose.\n")
    assert [s["title"] for s in secs] == ["Real"] and not report["tells"], (secs, report)
    assert "Final prose." in secs[0]["paragraphs"]


@case
def code_fence_type_must_match():
    secs, report = read_markdown_fixture("# Real\n\n~~~\n```\n# Fake\n~~~\n\nFinal prose.\n")
    assert [s["title"] for s in secs] == ["Real"] and secs[0]["paragraphs"] == ["Final prose."], secs
    assert not report["coverage"]["unclosed_code_fence"]


@case
def unclosed_code_fence_is_reported_and_remains_code():
    secs, report = read_markdown_fixture("# Real\n\n```\n# Fake\nIn today's world, experts agree.\n")
    assert report["coverage"]["unclosed_code_fence"] and not report["tells"]
    assert [s["title"] for s in secs] == ["Real"]


@case
def table_without_outer_pipes_is_not_prose():
    secs, report = read_markdown_fixture("# Real\n\nClear prose.\n\nClaim | Source\n--- | ---\nAt its core | Smith\n")
    assert secs[0]["paragraphs"] == ["Clear prose."] and not report["tells"], (secs, report)
    assert "3 table lines" in report["coverage"]["skipped"]


@case
def multiline_footnote_is_masked_as_a_whole():
    secs, report = read_markdown_fixture("# Real\n\nClear prose.\n\n[^smith]: Smith (2024).\n    In today's world, experts agree.\n\n    More footnote text.\n\nFinal prose.\n")
    assert secs[0]["paragraphs"] == ["Clear prose.", "Final prose."] and not report["tells"], (secs, report)


def docx_level_fixture(direct=None, child=None):
    attrs = f'<w:outlineLvl w:val="{direct}"/>' if direct is not None else ""
    body = w("p", w("pPr", '<w:pStyle w:val="MyChapter"/>' + attrs) + w("r", w("t", "Target paragraph")))
    body += para("Following body paragraph.")
    child_properties = w("pPr", f'<w:outlineLvl w:val="{child}"/>') if child is not None else ""
    styles = w("style", '<w:basedOn w:val="Heading1"/>' + child_properties, ' w:type="paragraph" w:styleId="MyChapter"')
    styles += w("style", w("pPr", '<w:outlineLvl w:val="0"/>'), ' w:type="paragraph" w:styleId="Heading1"')
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp, "outline.docx")
        ns = ' xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("word/document.xml", w("document", w("body", body), ns))
            z.writestr("word/styles.xml", w("styles", styles, ns))
        return ls.read_docx(path)


@case
def direct_outline_nine_overrides_heading_style():
    secs = docx_level_fixture(direct=9)
    assert [s["title"] for s in secs] == ["(before first heading)"] and "Target paragraph" in secs[0]["paragraphs"], secs


@case
def child_style_outline_nine_overrides_heading_parent():
    secs = docx_level_fixture(child=9)
    assert [s["title"] for s in secs] == ["(before first heading)"], secs


@case
def direct_heading_level_overrides_body_style():
    secs = docx_level_fixture(direct=1, child=9)
    assert [s["title"] for s in secs] == ["Target paragraph"], secs


@case
def reading_markdown_resets_prior_docx_coverage():
    docx_level_fixture()
    _, report = read_markdown_fixture("# Real\n\nProse.\n")
    assert "heading_styles_resolved" not in report["coverage"], report["coverage"]


if __name__ == "__main__":
    failed = 0
    for fn in CASES:
        try:
            fn()
            print(f"PASS  {fn.__name__}")
        except AssertionError as exc:
            failed += 1
            print(f"FAIL  {fn.__name__}\n      {str(exc)[:300]}")
    print(f"\n{len(CASES) - failed}/{len(CASES)} passed")
    sys.exit(1 if failed else 0)
