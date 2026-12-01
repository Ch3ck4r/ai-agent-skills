#!/usr/bin/env python3
"""Mechanical check of a humanizer rewrite against its source.

Compares what a rewrite must preserve (numbers, ranges, citations, legal
references, URLs and DOIs, quotations, acronyms, optional protected terms)
and reports hedge, negation and dash statistics. It gives evidence, not a
verdict: a human or the model decides what an error means in context.

Usage:
    python rewrite_check.py SOURCE REWRITE [--lang de|en] [--terms FILE]
                            [--allow-em] [--json]
    python rewrite_check.py MATERIAL DRAFT --draft [--material FILE ...]

Editing (default): anything added or lost between SOURCE and REWRITE.
Drafting (--draft): only what DRAFT adds beyond MATERIAL is an error;
citations are compared by first author and year, citation-locator pairs are
compared as triples, quotations must occur verbatim in the material, unused
material is listed for information.

Limits: it matches extracted items. It does not check whether a claim survived,
whether a locator belongs to the source it is attached to, or whether a
qualifier still governs the same sentence. Unpaired quote marks, unsupported
compound-unit tails and ambiguous source/locator units are reported as unchecked.
The known unit vocabulary and supported citation syntax are not exhaustive.

Exit codes: 0 no errors, 1 errors found, 2 usage error.
Standard library only (Python 3.8+).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

EM, EN = "\u2014", "\u2013"

RE_URL = re.compile(r"https?://[^\s)\]>]+|\bdoi:\s*[^\s)\]]+|\b10\.\d{4,9}/[^\s)\]]+", re.I)
RE_RANGE = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)?\s?[\u2013\-]\s?\d+(?:[.,]\d+)?(?![\w])")
UNIT_SYMBOLS = "% ‰ € $ £ mg kg µg μg ug g t ml l L mm cm dm m km nm µm μm ms s min h d Hz kHz MHz GHz B kB MB GB TB bit K °C °F ° pp p S Mio. Mrd. EUR USD GBP CHF".split()
UNITS = "|".join(re.escape(u) for u in sorted(UNIT_SYMBOLS, key=len, reverse=True))
UNIT_ATOM = rf"(?:{UNITS})(?:\^?[+−-]?\d+|[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+)?(?![\w])"
UNIT_EXPRESSION = rf"{UNIT_ATOM}(?:(?:[ \t]*[/·⋅*][ \t]*|[ \t]+){UNIT_ATOM})*"
RE_NUM = re.compile(rf"(?<![\w])([-−–+]?)(\d+(?:[.,]\d+)*)([ \t]?(?:{UNIT_EXPRESSION}))?")


def numbers(text: str) -> Counter:
    """Known simple/compound units stay attached to their signed value."""
    out = Counter()
    for sign, value, unit in RE_NUM.findall(text):
        sign = "-" if sign in ("-", "\u2212", "\u2013") else ""
        unit = re.sub(r"\s*([/·⋅*])\s*", r"\1", squash(unit or ""))
        out[f"{sign}{value}{unit}"] += 1
    return out


def unchecked_units(text: str) -> list:
    """Recognized unit followed by an unsupported compound tail needs review."""
    return [text[m.start():m.end() + 35] for m in RE_NUM.finditer(text)
            if m.group(3) and re.match(r"[ \t]*[/·⋅*]", text[m.end():])]
RE_PAREN_YEAR = re.compile(r"\([^()]*\b(?:1[6-9]|20)\d{2}[a-z]?\b[^()]*\)")
RE_NARRATIVE = re.compile(
    r"\b([A-ZÄÖÜ][\w'’\-]+(?:\s+(?:et al\.|und|and|&)(?:\s+[A-ZÄÖÜ][\w'’\-]+)?)?)\s*\((?:1[6-9]|20)\d{2}[a-z]?"
)
RE_BRACKET_CITE = re.compile(r"\[\d+(?:\s*[,\u2013\-]\s*\d+)*\]")
RE_LEGAL = re.compile(
    r"(?:§§?|Art\.|Artikel|Article|Erwägungsgrund|ErwG|Recital)\s*\d+[a-z]?"
    r"(?:\s*[\u2013-]\s*\d+[a-z]?)?(?:\s*\(\d+\))?"
    r"(?:\s*(?:Abs\.|Absatz|UAbs\.|S\.|Satz|Nr\.|lit\.)\s*[\w]+)*"
    r"(?:\s+[A-ZÄÖÜ][\w\-]*)?"
)
QUOTE_PAIRS = [("\u201e", "\u201c"), ("\u201c", "\u201d"), ("\u00bb", "\u00ab"), ("\u00ab", "\u00bb"),
               ("\u201a", "\u2018"), ("\u2018", "\u2019"), ("\u203a", "\u2039"), ("\u2039", "\u203a"),
               ('"', '"'), ("'", "'")]
RE_ACRONYM = re.compile(r"(?<![\w])[A-ZÄÖÜ]{2,}[0-9]*(?![a-zäöüß])")

NAME = r"[A-ZÄÖÜ][A-Za-zÄÖÜäöüßéèáàóíñçø'’\-]+"
COAUTH = rf"(?:\s+et\s+al\.?|\s+(?:and|&|und)\s+{NAME})?"
YEAR = r"((?:1[6-9]|20)\d{2}[a-z]?)\b"
RE_KEY_STRICT = re.compile(rf"\b({NAME}){COAUTH}(?:,\s*|\s*\(\s*){YEAR}")
RE_KEY_LOOSE = re.compile(rf"\b({NAME}){COAUTH}(?:,\s*|\s*\(\s*|\s+){YEAR}")
RE_FOOTNOTE_DEF = re.compile(r"^\s*\[\^([^\]]+)\]:\s*(.+)$", re.M)
RE_GAP = re.compile(r"\[(?:source needed|source\?|citation needed|Beleg fehlt|Beleg\?|Quelle fehlt)[^\]]*\]", re.I)


RE_LOCATOR = re.compile(r"(?:pp?\.|S\.|Seite|page|para\.|Rn\.|Abs\.)\s*(\d+(?:\s*[\u2013-]\s*\d+)?)")


def locator_inventory(text: str) -> tuple:
    """Bind only within one note/sentence containing one source and one locator.

    Multiple source or locator candidates are explicitly ambiguous. This is a
    syntax check, never verification that the page supports the claim.
    """
    pairs, unchecked = set(), []
    sentences = re.split(r"\n+|(?<=[.!?])\s+(?=[A-ZÄÖÜ]|(?:pp?|S|Rn|Abs)\.\s*\d)", text)
    units = []
    for sentence in sentences:
        # A semicolon often separates clauses of the same sourced note. Split it
        # only when this sentence actually contains more than one source identity.
        units.extend(sentence.split(";") if len(citation_keys(sentence, loose=True)) > 1 else [sentence])
    for unit in units:
        keys = citation_keys(unit, loose=True)
        locs = {squash(m.group(1)).replace(" ", "") for m in RE_LOCATOR.finditer(unit)}
        if not locs:
            continue
        if len(keys) == 1 and len(locs) == 1:
            a, y = next(iter(keys))
            pairs.add((a, y, next(iter(locs))))
        else:
            unchecked.append({"span": squash(unit)[:180], "keys": sorted(keys),
                              "locators": sorted(locs), "reason": "source/locator binding is ambiguous"})
    return pairs, unchecked


def citation_locators(text: str) -> set:
    return locator_inventory(text)[0]


def citation_keys(text: str, loose: bool) -> set:
    rx = RE_KEY_LOOSE if loose else RE_KEY_STRICT
    return {(m.group(1).lower(), m.group(2)) for m in rx.finditer(text)}


HEDGES = {
    "de": ["kann", "können", "könnte", "könnten", "dürfte", "dürften", "möglicherweise",
           "vermutlich", "wahrscheinlich", "eventuell", "tendenziell", "scheint", "scheinen",
           "deutet darauf hin", "deuten darauf hin", "legt nahe", "legen nahe", "lässt vermuten",
           "weitgehend", "überwiegend", "teilweise", "eher", "offenbar", "anscheinend",
           "grundsätzlich", "in der regel", "sollte", "sollten"],
    "en": ["may", "might", "could", "can", "likely", "unlikely", "possibly", "perhaps",
           "probably", "suggests", "suggest", "indicates", "indicate", "appears", "appear",
           "seems", "seem", "tend to", "tends to", "largely", "partly", "in part",
           "generally", "typically", "arguably", "should"],
}
MODALS = {
    "de": {"obligation": ["muss", "müssen", "hat zu", "haben zu", "ist verpflichtet", "sind verpflichtet",
                          "erforderlich", "zwingend"],
           "recommendation": ["soll", "sollen", "sollte", "sollten", "empfohlen", "empfiehlt"],
           "permission": ["darf", "dürfen", "kann", "können", "zulässig", "gestattet"],
           "prohibition": ["darf nicht", "dürfen nicht", "unzulässig", "verboten", "keinesfalls"],
           "exception": ["grundsätzlich", "in der regel", "im regelfall", "vorbehaltlich", "es sei denn",
                         "sofern nicht", "ausnahmsweise"]},
    "en": {"obligation": ["must", "shall", "is required to", "are required to", "has to", "have to",
                          "mandatory", "required"],
           "recommendation": ["should", "ought to", "recommended", "advisable"],
           "permission": ["may", "can", "is permitted", "are permitted", "is allowed", "are allowed",
                          "optional"],
           "prohibition": ["must not", "shall not", "may not", "prohibited", "not permitted"],
           "exception": ["in principle", "as a rule", "generally", "unless", "except", "subject to",
                         "save where"]},
}
NEGATIONS = {
    "de": ["nicht", "kein", "keine", "keinen", "keinem", "keiner", "keines", "nie", "niemals", "ohne"],
    "en": ["not", "no", "never", "without", "n't"],
}
GERMAN_MARKERS = ["der", "die", "das", "und", "nicht", "ist", "mit", "den", "für", "wird", "sich", "auf"]
ENGLISH_MARKERS = ["the", "and", "of", "to", "is", "that", "with", "for", "are", "this", "on", "be"]


def norm(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    return text.replace("\u00a0", " ").replace("\u202f", " ")


def squash(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def detect_lang(text: str) -> str:
    words = re.findall(r"[a-zäöüß]+", text.lower())
    de = sum(words.count(w) for w in GERMAN_MARKERS)
    en = sum(words.count(w) for w in ENGLISH_MARKERS)
    return "de" if de >= en else "en"


def legal_refs(text: str) -> Counter:
    out = Counter()
    for m in RE_LEGAL.finditer(text):
        ref = squash(m.group(0))
        parts = ref.split(" ")
        # keep a trailing token only if it looks like a law abbreviation (>= 2 capitals)
        if len(parts) > 1 and sum(ch.isupper() for ch in parts[-1]) < 2 and not parts[-1][0].isdigit():
            if not re.match(r"^(?:Abs\.|Absatz|UAbs\.|S\.|Satz|Nr\.|lit\.)$", parts[-2] if len(parts) > 1 else ""):
                ref = " ".join(parts[:-1])
        out[ref] += 1
    return out


def quote_inventory(text: str) -> tuple:
    """Nested paired quotations without a length cap; apostrophes are not openers."""
    opens = dict(QUOTE_PAIRS)
    marks = set(opens) | set(opens.values())
    stack, spans, unchecked = [], [], []
    for i, ch in enumerate(text):
        if ch not in marks:
            continue
        before = text[i - 1] if i else " "
        after = text[i + 1] if i + 1 < len(text) else " "
        if ch in ("'", "’") and before.isalnum() and after.isalnum():
            continue  # contractions and possessives inside words
        if stack and ch == stack[-1][1]:
            start, _ = stack.pop()
            spans.append((start, i + 1, text[start + 1:i]))
        elif ch in ("'", "’") and before.isalnum():
            continue  # trailing possessive apostrophe outside a quotation
        elif ch in opens and not after.isspace() and after:
            stack.append((i, opens[ch]))
        else:
            unchecked.append(f"unpaired or ambiguous {ch!r} at character {i + 1}")
    unchecked.extend(f"unclosed {text[start]!r} at character {start + 1}" for start, _ in stack)
    # Markdown block quotations have explicit boundaries even without quote marks.
    for m in re.finditer(r"(?:^ {0,3}>[^\n]*(?:\n|$))+", text, re.M):
        body = re.sub(r"^ {0,3}> ?", "", m.group(0), flags=re.M)
        spans.append((m.start(), m.end(), body))
    return spans, unchecked


def quotations(text: str) -> Counter:
    return Counter(squash(body) for _, _, body in quote_inventory(text)[0] if body.strip())


def unbalanced_quotes(text: str) -> list:
    return quote_inventory(text)[1]


AMBIGUOUS_MODALS = {"en": {"may", "may not", "can", "should"},
                    "de": {"kann", "können", "soll", "sollen", "sollte", "sollten"}}


def modality_inventory(text: str, lang: str) -> tuple:
    """Longest, nonoverlapping phrases; ambiguous modals need context review."""
    low = re.sub(r"\s+", " ", text.lower())
    out = dict.fromkeys(MODALS[lang], 0)
    candidates = []
    for cat, phrases in MODALS[lang].items():
        for phrase in phrases:
            for m in re.finditer(r"(?<![\wäöüß])" + re.escape(phrase) + r"(?![\wäöüß])", low):
                candidates.append((m.start(), m.end(), cat, phrase))
    chosen, ambiguous = [], []
    for start, end, cat, phrase in sorted(candidates, key=lambda x: (-(x[1] - x[0]), x[0])):
        if any(start < b and end > a for a, b in chosen):
            continue
        chosen.append((start, end))
        if phrase in AMBIGUOUS_MODALS[lang]:
            ambiguous.append({"phrase": phrase, "context": low[max(0, start - 45):end + 70]})
        else:
            out[cat] += 1
    return out, ambiguous


def modality(text: str, lang: str) -> dict:
    return modality_inventory(text, lang)[0]


def count_phrases(text: str, phrases) -> Counter:
    low = text.lower()
    out = Counter()
    for p in phrases:
        if p == "n't":
            n = low.count("n't")
        else:
            n = len(re.findall(r"(?<![\wäöüß])" + re.escape(p) + r"(?![\wäöüß])", low))
        if n:
            out[p] = n
    return out


def paragraphs(text: str):
    return [p for p in re.split(r"\n\s*\n", text) if p.strip()]


def dash_stats(text: str) -> dict:
    return {
        "em_dash": text.count(EM),
        "spaced_en_dash": len(re.findall(r"\s\u2013\s", text)),
        "range_en_dash": len(re.findall(r"\d\u2013\d", text)),
        "spaced_hyphen": len(re.findall(r"(?<=\w) - (?=\w)", text)),
        "double_hyphen": text.count("--"),
        "paragraphs": len(paragraphs(text)),
        "words": len(text.split()),
    }


def diff(src: Counter, out: Counter):
    missing = src - out
    added = out - src
    return sorted(missing.elements()), sorted(added.elements())


def check(source: str, rewrite: str, lang: str | None, terms, allow_em: bool, draft: bool = False) -> dict:
    source, rewrite = norm(source), norm(rewrite)
    lang = lang or detect_lang(source)
    errors, warnings, info = [], [], []
    if draft:
        return check_draft(source, rewrite, lang, allow_em, errors, warnings, info)

    def cmp(label, extractor, severity_missing="error", severity_added="error"):
        miss, add = diff(extractor(source), extractor(rewrite))
        if miss:
            (errors if severity_missing == "error" else warnings).append({"check": label, "missing": miss})
        if add:
            (errors if severity_added == "error" else warnings).append({"check": label, "added": add})

    cmp("urls_dois", lambda t: Counter(squash(u) for u in RE_URL.findall(t)))
    cmp("ranges", lambda t: Counter(squash(r) for r in RE_RANGE.findall(t)))
    no_url = lambda t: RE_URL.sub(" ", t)
    cmp("numbers", lambda t: numbers(no_url(t)))
    cmp("citation_keys", lambda t: Counter(f"{a} {y}" for a, y in citation_keys(t, loose=False)))
    cmp("footnotes", lambda t: Counter(f"[^{k}] {squash(v)}" for k, v in RE_FOOTNOTE_DEF.findall(t)))
    cmp("citations_parenthetical", lambda t: Counter(squash(c) for c in RE_PAREN_YEAR.findall(t)))
    cmp("citations_narrative", lambda t: Counter(squash(c) for c in RE_NARRATIVE.findall(t)))
    cmp("citations_numeric", lambda t: Counter(squash(c) for c in RE_BRACKET_CITE.findall(t)))
    cmp("legal_references", legal_refs)
    for label, text_ in (("source", source), ("rewrite", rewrite)):
        if unchecked_units(no_url(text_)):
            warnings.append({"check": "units_unchecked", "where": label,
                             "spans": unchecked_units(no_url(text_)),
                             "note": "compound unit is outside the supported unit vocabulary"})
    markers = lambda t: re.findall(r"\[\^([^\]]+)\](?!:)", t)
    if markers(source) != markers(rewrite):
        warnings.append({"check": "footnote_anchors_unchecked", "source": markers(source),
                         "rewrite": markers(rewrite),
                         "note": "footnote marker order or identity changed; compare each anchor with its claim"})

    q_miss, q_add = diff(quotations(source), quotations(rewrite))
    for q in q_miss:
        (errors if len(q.split()) >= 4 else warnings).append(
            {"check": "quotations", "missing": [q],
             "note": "4+ words: likely a direct quotation" if len(q.split()) >= 4 else "short: may be a scare quote"})
    if q_add:
        warnings.append({"check": "quotations", "added": q_add})

    src_ac, out_ac = set(RE_ACRONYM.findall(source)), set(RE_ACRONYM.findall(rewrite))
    if src_ac - out_ac:
        warnings.append({"check": "acronyms", "missing": sorted(src_ac - out_ac)})
    if out_ac - src_ac:
        warnings.append({"check": "acronyms", "added": sorted(out_ac - src_ac),
                         "note": "new names or standards may be invented entities"})

    for term in terms:
        if term in source and term not in rewrite:
            errors.append({"check": "protected_terms", "missing": [term]})

    h_src, h_out = count_phrases(source, HEDGES[lang]), count_phrases(rewrite, HEDGES[lang])
    h_miss, h_add = diff(h_src, h_out)
    if h_miss:
        warnings.append({"check": "hedges_F2", "missing": h_miss,
                         "note": "a removed hedge may raise claim certainty"})
    if h_add:
        warnings.append({"check": "hedges_F2", "added": h_add,
                         "note": "an added hedge may lower claim certainty"})

    m_src, amb_src = modality_inventory(source, lang)
    m_out, amb_out = modality_inventory(rewrite, lang)
    moved = {k: [m_src[k], m_out[k]] for k in m_src if m_src[k] != m_out[k]}
    if moved:
        errors.append({"check": "commitment_F6", "changed": moved,
                       "note": "obligation, recommendation, permission or prohibition moved a level"})
    else:
        info.append({"check": "commitment_F6", "counts": m_out,
                     "note": "category totals match; which sentence each modal governs is not checked"})
    if amb_src or amb_out:
        warnings.append({"check": "modality_ambiguous", "source": amb_src, "rewrite": amb_out,
                         "note": "read in context: epistemic possibility, ability, permission and recommendation are not resolved by keyword counts"})
    for label, text_ in (("source", source), ("rewrite", rewrite)):
        for u in unbalanced_quotes(text_):
            warnings.append({"check": "quotations_unchecked", "where": label, "marks": u,
                             "note": "unpaired quotation marks: this span was not compared"})

    n_src, n_out = count_phrases(source, NEGATIONS[lang]), count_phrases(rewrite, NEGATIONS[lang])
    if sum(n_src.values()) != sum(n_out.values()):
        info.append({"check": "negations", "source": sum(n_src.values()), "rewrite": sum(n_out.values()),
                     "note": "expected when S1 contrasts were removed; otherwise check for a flipped meaning"})

    d_src, d_out = dash_stats(source), dash_stats(rewrite)
    info.append({"check": "dashes", "source": d_src, "rewrite": d_out})
    if d_out["range_en_dash"] < d_src["range_en_dash"]:
        errors.append({"check": "range_dashes", "note": "an en dash inside a range was changed or lost"})
    typography(rewrite, d_out, lang, allow_em, warnings)
    info.append({"check": "limits", "note": "extracted items only; claim survival, source support, modal scope and unrecognized notation need manual comparison"})
    return {"lang": lang, "errors": errors, "warnings": warnings, "info": info,
            "ok": not errors}


def typography(rewrite: str, d_out: dict, lang: str, allow_em: bool, warnings: list) -> None:
    """allow_em means the document or writer sample has an established dash convention."""
    if lang == "de":
        if d_out["em_dash"]:
            warnings.append({"check": "typography_de", "note": f"{d_out['em_dash']} em dash(es) left; German uses ' – '"})
        if d_out["spaced_hyphen"]:
            warnings.append({"check": "typography_de", "note": f"{d_out['spaced_hyphen']} spaced hyphen(s) used as dash"})
        paras = max(d_out["paragraphs"], 1)
        if not allow_em and d_out["spaced_en_dash"] / paras > 1:
            warnings.append({"check": "I2_gedankenstrich_rate",
                             "note": f"{d_out['spaced_en_dash']} Gedankenstriche in {paras} paragraph(s)"})
        if re.search(r"(?<![„\w])“[^”„]{1,200}”", rewrite):
            warnings.append({"check": "typography_de", "note": "English quotation marks in German text"})
    elif not allow_em:
        connectors = d_out["em_dash"] + d_out["double_hyphen"] + d_out["spaced_hyphen"] + d_out["spaced_en_dash"]
        paras = max(d_out["paragraphs"], 1)
        if connectors / paras > 1:
            warnings.append({"check": "typography_en",
                             "note": f"{connectors} dash connector(s) in {paras} paragraph(s): read as a possible I2 "
                                     f"cluster. Em dashes and spaced en dashes are standard punctuation; "
                                     f"pass --house-style when the document has a settled convention"})


def unanchored_sentences(draft: str) -> list:
    """Declarative sentences carrying no citation, locator or gap marker."""
    body = re.sub(r"```.*?```", " ", draft, flags=re.S)
    for ab in ("et al.", "e.g.", "i.e.", "cf.", "vgl.", "z. B.", "S.", "pp.", "p.", "Abs.", "Art.", "Nr.", "Rn."):
        body = re.sub(r"(?<![\w])" + re.escape(ab), lambda m: m.group(0).replace(".", "\u0000"), body, flags=re.I)
    out = []
    for s in re.split(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ\"\u201e(])", body):
        s = squash(s.replace("\u0000", "."))
        if len(s.split()) < 6 or s.startswith(("-", "*", "#")):
            continue
        if RE_KEY_LOOSE.search(s) or RE_BRACKET_CITE.search(s) or RE_GAP.search(s) \
                or RE_LEGAL.search(s) or RE_LOCATOR.search(s) or re.search(r"\[\^", s):
            continue
        out.append(s[:120])
    return out


def check_draft(material: str, draft: str, lang: str, allow_em: bool, errors: list, warnings: list, info: list) -> dict:
    """Drafting: the draft may use less than the material, never more."""
    def added(label, extractor, severity="error"):
        extra = sorted(set(extractor(draft)) - set(extractor(material)))
        if extra:
            (errors if severity == "error" else warnings).append(
                {"check": label, "not_in_material": extra})
        unused = sorted(set(extractor(material)) - set(extractor(draft)))
        return unused

    no_url = lambda s: RE_URL.sub(" ", s)
    unused = {}
    unused["urls_dois"] = added("urls_dois", lambda s: {squash(u) for u in RE_URL.findall(s)})
    unused["ranges"] = added("ranges", lambda s: {squash(r) for r in RE_RANGE.findall(s)})
    unused["numbers"] = added("numbers", lambda s: set(numbers(no_url(s))))
    unused["legal_references"] = added("legal_references", lambda s: set(legal_refs(s)))
    unused["citations_numeric"] = added("citations_numeric", lambda s: {squash(c) for c in RE_BRACKET_CITE.findall(s)})
    keys_draft, keys_mat = citation_keys(draft, loose=False), citation_keys(material, loose=True)
    if keys_draft - keys_mat:
        errors.append({"check": "citations", "not_in_material":
                       sorted(f"{a.title()} {y}" for a, y in keys_draft - keys_mat)})
    unused["citations"] = sorted(f"{a.title()} {y}" for a, y in citation_keys(material, loose=False) - keys_draft)

    loc_mat, loc_mat_unclear = locator_inventory(material)
    loc_out, loc_out_unclear = locator_inventory(draft)
    known_keys = {(a, y) for a, y, _ in loc_mat}
    ambiguous_keys = {tuple(key) for item in loc_mat_unclear for key in item["keys"]}
    loc_extra = loc_out - loc_mat
    loc_errors = {p for p in loc_extra if p[:2] in known_keys - ambiguous_keys}
    if loc_errors:
        errors.append({"check": "citation_locators", "not_in_material":
                       sorted(f"{a.title()} {y} @ {l}" for a, y, l in loc_errors),
                       "note": "this source/locator pair does not occur in the material"})
    if loc_mat_unclear or loc_out_unclear or loc_extra - loc_errors:
        warnings.append({"check": "citation_locators_unchecked", "material": loc_mat_unclear,
                         "draft": loc_out_unclear,
                         "unverified_pairs": sorted(loc_extra - loc_errors),
                         "note": "no unambiguous local source/locator binding; verify against the material"})
    fn_extra = {f"[^{k}] {squash(v)}" for k, v in RE_FOOTNOTE_DEF.findall(draft)} - \
               {f"[^{k}] {squash(v)}" for k, v in RE_FOOTNOTE_DEF.findall(material)}
    if fn_extra:
        errors.append({"check": "footnotes", "not_in_material": sorted(fn_extra)})

    flat = squash(material)
    material_quotes = quotations(material)
    for q in quotations(draft):
        if squash(q) not in flat and not any(q in body for body in material_quotes):
            (errors if len(q.split()) >= 4 else warnings).append(
                {"check": "quotations", "not_in_material": [q],
                 "note": "a quotation must occur verbatim in the verified material"})

    ac_extra = set(RE_ACRONYM.findall(draft)) - set(RE_ACRONYM.findall(material))
    if ac_extra:
        warnings.append({"check": "acronyms", "not_in_material": sorted(ac_extra)})
    gaps = RE_GAP.findall(draft)
    info.append({"check": "gap_markers", "count": len(gaps), "markers": gaps})
    unanchored = unanchored_sentences(draft)
    if unanchored:
        warnings.append({"check": "unanchored_claims", "sentences": unanchored,
                         "note": "no citation, locator or gap marker: check that the claim comes from the material"})
    for u in unbalanced_quotes(draft):
        warnings.append({"check": "quotations_unchecked", "marks": u,
                         "note": "unpaired quotation marks: this span was not compared"})
    if unchecked_units(no_url(draft)):
        warnings.append({"check": "units_unchecked", "spans": unchecked_units(no_url(draft)),
                         "note": "compound unit is outside the supported unit vocabulary"})
    modals, ambiguous = modality_inventory(draft, lang)
    if ambiguous:
        warnings.append({"check": "modality_ambiguous", "draft": ambiguous,
                         "note": "resolve epistemic/deontic meaning from the claim and its source"})
    info.append({"check": "modality", "draft": modals,
                 "note": "commitment levels in the draft; their match to the material is not checked"})
    info.append({"check": "limits",
                 "note": "matches extracted items only: claim survival and locator-to-source binding are unchecked"})
    info.append({"check": "hedges", "draft": dict(count_phrases(draft, HEDGES[lang])),
                 "note": "certainty must match the evidence in the material; compare claim by claim"})
    info.append({"check": "unused_material", **{k: v for k, v in unused.items() if v}})
    d_out = dash_stats(draft)
    info.append({"check": "dashes", "draft": d_out})
    typography(draft, d_out, lang, allow_em, warnings)
    return {"lang": lang, "mode": "draft", "errors": errors, "warnings": warnings, "info": info,
            "ok": not errors}


def render(result: dict) -> str:
    lines = [f"rewrite_check  mode={result.get('mode', 'edit')}  lang={result['lang']}  "
             f"errors={len(result['errors'])}  warnings={len(result['warnings'])}"]
    for level in ("errors", "warnings", "info"):
        for item in result[level]:
            label = level[:-1].upper() if level != "info" else "INFO"
            rest = {k: v for k, v in item.items() if k != "check"}
            lines.append(f"  {label:7} {item['check']}: {json.dumps(rest, ensure_ascii=False)}")
    lines.append("RESULT: " + ("no errors" if result["ok"] else "errors found"))
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("source")
    ap.add_argument("rewrite")
    ap.add_argument("--lang", choices=["de", "en"])
    ap.add_argument("--terms", help="file with one protected term per line")
    ap.add_argument("--allow-em", "--house-style", dest="allow_em", action="store_true",
                    help="the document or writer sample has an established dash convention")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--draft", action="store_true", help="drafting: SOURCE is the material, REWRITE the draft")
    ap.add_argument("--material", nargs="*", default=[], help="further material files (with --draft)")
    try:
        args = ap.parse_args(argv)
        src = Path(args.source).read_text(encoding="utf-8")
        out = Path(args.rewrite).read_text(encoding="utf-8")
        for extra in args.material:
            src += "\n\n" + Path(extra).read_text(encoding="utf-8")
        terms = []
        if args.terms:
            terms = [t.strip() for t in Path(args.terms).read_text(encoding="utf-8").splitlines() if t.strip()]
    except (OSError, UnicodeDecodeError) as exc:
        print(f"usage error: {exc}", file=sys.stderr)
        return 2
    result = check(src, out, args.lang, terms, args.allow_em, draft=args.draft)
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else render(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
