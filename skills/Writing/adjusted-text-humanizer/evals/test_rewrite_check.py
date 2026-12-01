#!/usr/bin/env python3
"""Negative-mutation tests for scripts/rewrite_check.py.

Each test mutates a source in one controlled way and asserts that the checker
reports exactly the expected class of problem. Run: python evals/test_rewrite_check.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from rewrite_check import check  # noqa: E402

DE = ("Die Befunde deuten darauf hin, dass flache Rollen den Farbverbrauch um 12 % senken "
      "(Dorr et al., 2024, S. 12–15). Nach § 91 Abs. 2 AktG muss die Hüttenleitung ein "
      "Register führen. Yarrow (2023) spricht von „einer Zeichnung ohne sichtbare Faltung“. "
      "Details: https://doi.org/10.1000/xyz123")
EN = ("The results suggest that trays may show less pooling (Lee et al., 2024, pp. 45–47). "
      "See Article 9(2) of the AI Act and https://example.org/report.")


def run(src, out, lang, terms=(), allow_em=False):
    return check(src, out, lang, list(terms), allow_em)


def checks(result, level):
    return {item["check"] for item in result[level]}


CASES = []


def case(name):
    def deco(fn):
        CASES.append((name, fn))
        return fn
    return deco


@case("identical text passes")
def _():
    r = run(DE, DE, "de")
    assert r["ok"] and not r["warnings"], r


@case("changed number is an error")
def _():
    r = run(DE, DE.replace("12 %", "13 %"), "de")
    assert "numbers" in checks(r, "errors"), r


@case("added number is an error")
def _():
    r = run(DE, DE + " Das betrifft 40 Unternehmen.", "de")
    assert "numbers" in checks(r, "errors"), r


@case("range dash changed is an error")
def _():
    r = run(DE, DE.replace("S. 12–15", "S. 12-15"), "de")
    assert {"ranges", "range_dashes"} <= checks(r, "errors"), r


@case("citation reformatted is an error")
def _():
    r = run(DE, DE.replace("(Dorr et al., 2024, S. 12–15)", "(Dorr et al. 2024, S. 12–15)"), "de")
    assert "citations_parenthetical" in checks(r, "errors"), r


@case("legal reference shortened is an error")
def _():
    r = run(DE, DE.replace("§ 91 Abs. 2 AktG", "§ 91 AktG"), "de")
    assert "legal_references" in checks(r, "errors"), r


@case("direct quotation altered is an error")
def _():
    r = run(DE, DE.replace("einer Zeichnung ohne sichtbare Faltung", "einer Zeichnung ohne Faltung"), "de")
    assert "quotations" in checks(r, "errors"), r


@case("quotation marks normalized only is fine")
def _():
    src = DE.replace("„einer Zeichnung ohne sichtbare Faltung“", "\"einer Zeichnung ohne sichtbare Faltung\"")
    r = run(src, DE, "de")
    assert "quotations" not in checks(r, "errors"), r


@case("short scare quote removed is only a warning")
def _():
    src = DE + " Das sogenannte \"Framework\" hilft."
    out = DE + " Das Framework hilft."
    r = run(src, out, "de")
    assert "quotations" not in checks(r, "errors") and "quotations" in checks(r, "warnings"), r


@case("URL changed is an error")
def _():
    r = run(DE, DE.replace("xyz123", "xyz124"), "de")
    assert "urls_dois" in checks(r, "errors"), r


@case("removed hedge is a warning, not an error")
def _():
    r = run(DE, DE.replace("deuten darauf hin, dass", "zeigen, dass").replace("deutet darauf hin, dass", "zeigen, dass"), "de")
    assert r["ok"] and "hedges_F2" in checks(r, "warnings"), r


@case("em dash in German rewrite is a warning")
def _():
    r = run(DE, DE.replace("Details:", "Details —"), "de")
    assert "typography_de" in checks(r, "warnings"), r


@case("added acronym is a warning")
def _():
    r = run(DE, DE + " Das entspricht ISO-Vorgaben.", "de")
    assert "acronyms" in checks(r, "warnings"), r


@case("single English em dash is standard punctuation, no warning")
def _():
    out = EN.replace("pooling (", "incidents — (")
    assert "typography_en" not in checks(run(EN, out, "en"), "warnings"), run(EN, out, "en")


@case("dash as all-purpose connector warns, house style suppresses it")
def _():
    out = EN.replace("The results suggest", "The results — broadly — suggest") \
            .replace("trays may show", "trays — in our sample — may show") \
            .replace("less pooling", "less pooling — a real effect —")
    assert "typography_en" in checks(run(EN, out, "en"), "warnings"), run(EN, out, "en")
    assert "typography_en" not in checks(run(EN, out, "en", allow_em=True), "warnings")


@case("German dash rate: house style suppresses the I2 warning")
def _():
    out = DE.replace("Die Befunde", "Die Befunde – wie erwartet –").replace("Nach §", "Zudem – klar – nach §")
    assert "I2_gedankenstrich_rate" in checks(run(DE, out, "de"), "warnings")
    assert "I2_gedankenstrich_rate" not in checks(run(DE, out, "de", allow_em=True), "warnings")


@case("English article reference kept passes")
def _():
    r = run(EN, EN, "en")
    assert r["ok"], r


@case("protected term removed is an error")
def _():
    out = DE.replace("Register", "Verzeichnis")
    r = run(DE, out, "de", terms=["Register"])
    assert "protected_terms" in checks(r, "errors"), r


@case("language autodetect")
def _():
    assert check(DE, DE, None, [], False)["lang"] == "de"
    assert check(EN, EN, None, [], False)["lang"] == "en"


NOTES = ("- Rill et al. 2023: inventory of 212 trays; grooved rims rare (p. 7)\n"
         "- Brack & Wren (2024): single plate; suggests drying time matters more than rack height\n"
         "- Quote Brack & Wren 2024, p. 11: uneven ink settles at the edge\n"
         "- EU AI Act Art. 26 obliges deployers to assign human oversight\n")
GOOD = ("Grooved rims remain rare among the 212 trays counted by Rill et al. (2023, p. 7). "
        "One plate suggests that drying time matters more than rack height (Brack & Wren, 2024).")


def draft(out, material=NOTES):
    return check(material, out, "en", [], False, draft=True)


@case("draft: subset of material passes, citation format change is fine")
def _():
    r = draft(GOOD)
    assert r["ok"], r


@case("draft: citation not in material is an error")
def _():
    r = draft(GOOD + " Similar results appear elsewhere (Novak, 2021).")
    assert "citations" in checks(r, "errors"), r


@case("draft: invented page number is an error")
def _():
    r = draft(GOOD.replace("p. 7", "p. 14"))
    assert "numbers" in checks(r, "errors"), r


@case("draft: invented figure is an error")
def _():
    r = draft(GOOD.replace("212", "221"))
    assert "numbers" in checks(r, "errors"), r


@case("draft: quotation found verbatim in material passes")
def _():
    r = draft(GOOD + ' Ink "settles at the edge" (Brack & Wren, 2024, p. 11).')
    assert r["ok"], r


@case("draft: quotation not in material is an error")
def _():
    r = draft(GOOD + ' Ink "collects in a pool along the rim" (Brack & Wren, 2024, p. 11).')
    assert "quotations" in checks(r, "errors"), r


@case("draft: unused material is information, not an error")
def _():
    r = draft("Grooved rims remain rare (Rill et al., 2023, p. 7).")
    assert r["ok"] and any(i["check"] == "unused_material" for i in r["info"]), r


@case("draft: legal reference not in material is an error")
def _():
    r = draft(GOOD + " Art. 27 adds an impact assessment.")
    assert "legal_references" in checks(r, "errors") or "numbers" in checks(r, "errors"), r


@case("draft: gap markers are counted")
def _():
    r = draft(GOOD + " Adoption is rising [source needed].")
    gap = [i for i in r["info"] if i["check"] == "gap_markers"][0]
    assert gap["count"] == 1, r


@case("draft: German year phrases are not read as citations")
def _():
    mat = "Seit 2023 gilt die Pflicht (Rill et al., 2023)."
    r = check(mat, "Seit 2023 gilt die Pflicht, wie Rill et al. (2023) berichten.", "de", [], False, draft=True)
    assert r["ok"], r


# --- Regressions for the Codex review of 11.09.2026 (B06-B09, SP01-SP05) ---

@case("B06: a lost minus sign is an error")
def _():
    r = run("The effect was -0.5 (Lee, 2024).", "The effect was 0.5 (Lee, 2024).", "en")
    assert "numbers" in checks(r, "errors"), r


@case("B06: a changed unit is an error")
def _():
    r = run("Patients received 5 mg daily.", "Patients received 5 g daily.", "en")
    assert "numbers" in checks(r, "errors"), r


@case("B06: rewording the noun after a figure is not a number error")
def _():
    r = run("The study covers 212 firms.", "212 companies were studied.", "en")
    assert "numbers" not in checks(r, "errors"), r


@case("B07: Swiss quotation content is protected")
def _():
    src = "Sie schreibt «Governance braucht klare Verantwortung für jede Stufe»."
    r = run(src, src.replace("klare Verantwortung", "Verantwortung"), "de")
    assert "quotations" in checks(r, "errors"), r


@case("B07: British single quotation content is protected")
def _():
    src = "She wrote ‘governance needs clear owners at every level’."
    r = run(src, src.replace("clear owners", "owners"), "en")
    assert "quotations" in checks(r, "errors"), r


@case("B07: an apostrophe is not read as a quotation")
def _():
    src = "The board’s decision stands and the team’s report is final and complete."
    r = run(src, src.replace("is final and complete", "is final"), "en")
    assert "quotations" not in checks(r, "errors"), r


@case("B07: a quotation beyond the old 600-character cap is protected")
def _():
    long = "each governance decision is documented in the register " * 12
    r = run(f'He wrote "{long}and reviewed annually".', f'He wrote "{long}and reviewed".', "en")
    assert "quotations" in checks(r, "errors"), r


@case("B07: unpaired quotation marks are reported as unchecked")
def _():
    r = run("Er schreibt „Governance braucht Verantwortung.", "Er schreibt „Governance braucht Rollen.", "de")
    assert "quotations_unchecked" in checks(r, "warnings"), r


@case("B09: must -> are encouraged to is a commitment error")
def _():
    r = run("Deployers must document each decision.", "Deployers are encouraged to document each decision.", "en")
    assert "commitment_F6" in checks(r, "errors"), r


@case("B09: müssen -> sollen is a commitment error")
def _():
    r = run("Betreiber müssen jede Entscheidung dokumentieren.", "Betreiber sollen jede Entscheidung dokumentieren.", "de")
    assert "commitment_F6" in checks(r, "errors"), r


@case("B09: a dropped prohibition is a commitment error")
def _():
    r = run("Providers must not reuse the data.", "Providers may reuse the data.", "en")
    assert "commitment_F6" in checks(r, "errors"), r


@case("B09: legal grundsätzlich is tracked as an exception marker")
def _():
    r = run("Die Stelle muss grundsätzlich dokumentieren.", "Die Stelle muss dokumentieren.", "de")
    assert "commitment_F6" in checks(r, "errors"), r


@case("B09: rewording that keeps the commitment level passes")
def _():
    r = run("Deployers must document each decision.", "Each decision must be documented by deployers.", "en")
    assert r["ok"], r


@case("B08: a changed footnote author is an error")
def _():
    src = "Die Studie erfasst Maßnahmen.[^a]\n\n[^a]: Dorr, 2024, S. 12."
    r = run(src, src.replace("Dorr", "Schmidt"), "de")
    assert {"footnotes", "citation_keys"} & checks(r, "errors"), r


@case("B08 draft: a page from another source is an error")
def _():
    mat = "- Yarrow (2023), p. 7: boards are rare\n- Jones (2022), p. 11: roles matter"
    r = draft("Boards are rare (Yarrow, 2023, p. 11).", mat)
    assert "citation_locators" in checks(r, "errors"), r


@case("B08 draft: the correct source/locator pair passes")
def _():
    mat = "- Yarrow (2023), p. 7: boards are rare\n- Jones (2022), p. 11: roles matter"
    r = draft("Boards are rare (Yarrow, 2023, p. 7).", mat)
    assert r["ok"], r


@case("SP05: §§ 1–3 BGB -> HGB is a legal-reference error")
def _():
    r = run("Nach §§ 1–3 BGB gilt das.", "Nach §§ 1–3 HGB gilt das.", "de")
    assert "legal_references" in checks(r, "errors"), r


@case("B01 draft: an unanchored new claim is flagged")
def _():
    r = draft(GOOD + " All surveyed firms now operate a mature risk management program.")
    assert "unanchored_claims" in checks(r, "warnings"), r


@case("B01 draft: every sentence anchored gives no unanchored warning")
def _():
    assert "unanchored_claims" not in checks(draft(GOOD), "warnings"), draft(GOOD)


@case("draft reports its own limits")
def _():
    assert any(i["check"] == "limits" for i in draft(GOOD)["info"])


# 3.0.1: cover the causes found by independent probes, including valid edits.
@case("compound unit denominator is protected")
def _():
    assert "numbers" in checks(run("The dose was 5 mg/kg.", "The dose was 5 mg/g.", "en"), "errors")


@case("compound unit exponents and numerator are protected")
def _():
    for src, out in [("5 kg/m^3", "5 g/m^3"), ("5 m/s²", "5 m/s³"), ("5 kg m-3", "5 kg m-2")]:
        assert "numbers" in checks(run(src, out, "en"), "errors"), (src, out)


@case("compound unit whitespace is harmless")
def _():
    assert run("The dose was 5 mg / kg.", "The dose was 5 mg/kg.", "en")["ok"]


@case("unsupported compound unit tail is unchecked")
def _():
    r = run("The dose was 5 mg/customunit.", "The dose was 5 mg/customunit.", "en")
    assert "units_unchecked" in checks(r, "warnings"), r


@case("ASCII single quoted text is protected")
def _():
    r = run("She wrote 'governance needs clear individual responsibility'.",
            "She wrote 'governance rejects clear individual responsibility'.", "en")
    assert "quotations" in checks(r, "errors"), r


@case("ASCII quotation exceeding 8000 characters is protected")
def _():
    prefix = "governance " * 810
    r = run('She wrote "' + prefix + 'helps".', 'She wrote "' + prefix + 'hurts".', "en")
    assert "quotations" in checks(r, "errors"), r


@case("unclosed ASCII quotation is unchecked")
def _():
    for mark in ("'", '"'):
        r = run(f"She wrote {mark}governance needs clear responsibility.", f"She wrote {mark}governance requires clear responsibility.", "en")
        assert "quotations_unchecked" in checks(r, "warnings"), r


@case("contractions and trailing possessives are not quotation spans")
def _():
    src = "The board's report wasn't ready, and the teams' plans weren't final."
    r = run(src, src.replace("report wasn't ready", "report wasn't available"), "en")
    assert not ({"quotations", "quotations_unchecked"} & (checks(r, "warnings") | checks(r, "errors"))), r


@case("nested quotations and apostrophes preserve their contents")
def _():
    src = 'She wrote "the board\'s instruction was ‘record every decision promptly’ today".'
    r = run(src, src.replace("promptly", "later"), "en")
    assert "quotations" in checks(r, "errors"), r
    assert "quotations_unchecked" not in checks(run(src, src, "en"), "warnings")


@case("multiline Markdown block quotation is protected")
def _():
    src = "> Governance requires clear owners\n> and recurring review of decisions."
    r = run(src, src.replace("requires", "rejects"), "en")
    assert "quotations" in checks(r, "errors"), r


@case("synonymous obligation phrase is not double counted")
def _():
    r = run("Operators must keep a log.", "Operators are required to keep a log.", "en")
    assert r["ok"], r


@case("epistemic may to might requires context, not a permission error")
def _():
    r = run("The method may reduce errors.", "The method might reduce errors.", "en")
    assert "commitment_F6" not in checks(r, "errors") and "modality_ambiguous" in checks(r, "warnings"), r


@case("negated obligations are counted once")
def _():
    from rewrite_check import modality
    r = modality("Operators must not reuse the data.", "en")
    assert r["prohibition"] == 1 and r["obligation"] == 0, r


@case("locator preceding the source is bound within its note")
def _():
    mat = "p. 7 — Yarrow (2024): audits help. p. 11 — Jones (2023): roles help."
    r = draft("Audits help (Yarrow, 2024, p. 7).", mat)
    assert r["ok"], r


@case("ambiguous material locator is a warning, not invented certainty")
def _():
    mat = "Yarrow (2024) and Jones (2023) discuss audits on p. 7."
    r = draft("Audits are discussed (Yarrow, 2024, p. 7).", mat)
    assert r["ok"] and "citation_locators_unchecked" in checks(r, "warnings"), r


@case("separate notes never donate their locator to the previous source")
def _():
    from rewrite_check import citation_locators
    mat = "Yarrow (2024): audits help.\nJones (2023), p. 11: roles help."
    assert ("yarrow", "2024", "11") not in citation_locators(mat)


@case("semicolon within one source note keeps the locator attached")
def _():
    from rewrite_check import citation_locators
    mat = "- Rill et al. 2023: Inventar von 212 Holzplatten im Nebenraum; nur 18 % haben eine gebogene Kante (S. 7)"
    assert ("rill", "2023", "7") in citation_locators(mat)


@case("semicolon between separately sourced clauses keeps their own locators")
def _():
    from rewrite_check import citation_locators
    mat = "Yarrow (2024), p. 7: audits help; Jones (2023), p. 11: roles help"
    assert citation_locators(mat) == {("yarrow", "2024", "7"), ("jones", "2023", "11")}


@case("actual t10 development fixture preserves its known source locator pairs")
def _():
    here = Path(__file__).resolve().parent
    mat = (here / "cases/t10_en_entwurf_aus_notizen.txt").read_text(encoding="utf-8")
    out = (here / "outputs-iteration-1/t10_en_entwurf_aus_notizen.md").read_text(encoding="utf-8").split("\nOffene Punkte", 1)[0].strip()
    r = draft(out, mat)
    assert "citation_locators" not in checks(r, "errors"), r


@case("footnote marker permutation requires anchor review")
def _():
    src = "Audit.[^yarrow] Roles.[^jones]\n\n[^yarrow]: Yarrow, 2024.\n[^jones]: Jones, 2023."
    out = src.replace("Audit.[^yarrow] Roles.[^jones]", "Audit.[^jones] Roles.[^yarrow]")
    assert "footnote_anchors_unchecked" in checks(run(src, out, "en"), "warnings")


@case("standard-library frontmatter preserves the exact body")
def _():
    from check_package import frontmatter
    src = '---\nname: humanizer\nmetadata:\n  version: "3.0.1"\n---\n\n# Humanizer\nText.\n'
    fm, body = frontmatter(src, use_yaml=False)
    assert fm["metadata"]["version"] == "3.0.1" and body == "\n# Humanizer\nText.\n", (fm, body)


if __name__ == "__main__":
    failed = 0
    for name, fn in CASES:
        try:
            fn()
            print(f"PASS  {name}")
        except AssertionError as exc:
            failed += 1
            print(f"FAIL  {name}\n      {exc}")
    print(f"\n{len(CASES) - failed}/{len(CASES)} passed")
    sys.exit(1 if failed else 0)
