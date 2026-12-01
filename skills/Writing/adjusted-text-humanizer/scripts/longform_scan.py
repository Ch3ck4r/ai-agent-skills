#!/usr/bin/env python3
"""Document-level scan of a long text for the humanizer skill.

Reads Markdown (sections from '#' headings), plain text (paragraphs only) or
.docx (sections from heading styles; tracked deletions ignored, insertions kept,
table cells skipped). Lists candidates to read, not verdicts:

  openers / closers   formulas repeated across sections
  signposting         roadmap sentences (conventional; listed, not flagged)
  transitions         share of sentences opening with stacked transitions
  tells               strong-tell phrases with location
  dashes              paragraphs with em dashes or several spaced en dashes
  uniformity          sections whose paragraph lengths barely vary
  variants            spelling (-ize/-ise, -or/-our), hyphenation, --terms file
  acronyms            use before definition, definition missing
  coverage            which parts of the file were read and which were skipped

Usage: python longform_scan.py FILE [--terms FILE] [--lang de|en] [--json]
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
COVERAGE: dict = {}
TERMINAL_ABBREV = ["et al.", "etc.", "usw.", "ff.", "ebd.", "ibid."]
ABBREV = ["et al.", "e.g.", "i.e.", "cf.", "vs.", "pp.", "p.", "S.", "vgl.", "z. B.", "d. h.", "u. a.",
          "Abs.", "Art.", "Nr.", "Fig.", "Tab.", "No.", "Vol.", "Ed.", "eds.", "Dr.", "Prof."]
SUMMARY = {"en": ["in summary", "in sum", "taken together", "overall", "in conclusion", "to summarize",
                  "to sum up", "all in all", "ultimately", "in short", "thus", "hence"],
           "de": ["zusammenfassend", "insgesamt", "somit", "folglich", "abschließend", "alles in allem",
                  "kurz gesagt", "letztlich"]}
TRANSITIONS = {"en": ["moreover", "furthermore", "additionally", "in addition", "notably", "importantly",
                      "crucially", "indeed", "consequently"],
               "de": ["darüber hinaus", "zudem", "des weiteren", "ferner", "außerdem", "nicht zuletzt",
                      "hinzu kommt"]}
SIGNPOST = re.compile(r"^(?:this|the present|the following|the next) (?:section|chapter|part)|^in (?:this|the following|the next) "
                      r"(?:section|chapter)|^(?:section|chapter) \d|^(?:dieses|das folgende|das nächste) kapitel|"
                      r"^(?:dieser|der folgende|der nächste) abschnitt|^(?:kapitel|abschnitt) \d|^im folgenden", re.I)
TELLS = {"en": [r"\bnot (?:just|only|merely|simply)\b[^.]{0,60}\b(?:but|it'?s)\b", r"\bisn'?t (?:just|only|merely)\b",
                r"\bit'?s not (?:about )?[^.]{1,40}\bit'?s\b", r"here'?s the thing", r"the real question",
                r"let'?s (?:dive|delve)", r"\bat its core\b", r"it is (?:important|worth) (?:to note|noting)",
                r"in today'?s", r"\bpivotal\b", r"\btestament to\b", r"plays? an? (?:key|crucial|vital|pivotal|central) role",
                r"underscor\w* the (?:importance|need)", r"experts agree", r"\bdelve", r"\bseamless", r"\btapestry\b"],
         "de": [r"\bnicht nur\b[^.]{0,60}\bsondern\b", r"\bes geht nicht um\b", r"spielt eine (?:entscheidende|zentrale|wichtige) rolle",
                r"in der heutigen", r"\bgenau hier\b", r"unterstreicht (?:die|deren|dessen|seine|ihre) bedeutung",
                r"es ist wichtig zu", r"experten sind sich einig", r"studien zeigen", r"\beintauchen\b",
                r"\bnahtlos", r"\bganzheitlich"]}
US_UK = [("organization", "organisation"), ("behavior", "behaviour"), ("modeling", "modelling"),
         ("labor", "labour"), ("favor", "favour"), ("center", "centre"), ("defense", "defence"),
         ("analyze", "analyse"), ("catalog", "catalogue"), ("judgment", "judgement")]


def outline_value(element):
    if element is None:
        return None
    try:
        value = int(element.get(f"{W}val", ""))
    except ValueError:
        return None
    return value if 0 <= value <= 9 else None


def named_heading_level(style_id):
    m = re.fullmatch(r"(?:[Hh]eading|berschrift|[Üü]berschrift)\s?([1-9])", style_id)
    return int(m.group(1)) - 1 if m else None


def style_outline_levels(zf: zipfile.ZipFile) -> dict:
    """Nearest explicit level wins, including level 9 (body text)."""
    try:
        styles = ET.fromstring(zf.read("word/styles.xml"))
    except (KeyError, ET.ParseError):
        return {}
    info = {}
    for s in styles.iter(f"{W}style"):
        sid = s.get(f"{W}styleId", "")
        based = s.find(f"{W}basedOn")
        lvl = s.find(f"{W}pPr/{W}outlineLvl")
        info[sid] = (based.get(f"{W}val") if based is not None else None, outline_value(lvl))
    out = {}
    for sid in info:
        seen, chain, cur = set(), [], sid
        while cur and cur in info and cur not in seen:
            seen.add(cur)
            chain.append(cur)
            base, level = info[cur]
            if level is not None:
                out[sid] = level
                break
            cur = base
        if sid not in out:
            # Name fallback is needed for synthetic files without style properties.
            candidates = [named_heading_level(s) for s in chain]
            out[sid] = next((v for v in candidates if v is not None), None)
    return out


def heading_styles(zf: zipfile.ZipFile) -> set:
    return {sid for sid, level in style_outline_levels(zf).items() if level is not None and level < 9}


def read_docx(path: Path):
    with zipfile.ZipFile(path) as zf:
        root = ET.fromstring(zf.read("word/document.xml"))
        levels = style_outline_levels(zf)
    styles = {sid for sid, level in levels.items() if level is not None and level < 9}
    body = root.find(f"{W}body")
    table_paras = {id(p) for tbl in body.iter(f"{W}tbl") for p in tbl.iter(f"{W}p")}
    sections = [{"title": "(before first heading)", "paragraphs": []}]
    for p in body.iter(f"{W}p"):
        if id(p) in table_paras:
            continue
        texts = []

        def walk(node, skip=False):
            tag = node.tag
            if tag in (f"{W}del", f"{W}moveFrom"):
                skip = True
            if tag == f"{W}t" and not skip:
                texts.append(node.text or "")
            elif tag == f"{W}tab" and not skip:
                texts.append("\t")
            for child in node:
                walk(child, skip)

        walk(p)
        text = "".join(texts).strip()
        if not text:
            continue
        style = p.find(f"{W}pPr/{W}pStyle")
        val = style.get(f"{W}val", "") if style is not None else ""
        outline = p.find(f"{W}pPr/{W}outlineLvl")
        level = outline_value(outline) if outline is not None else levels.get(val, named_heading_level(val))
        is_heading = level is not None and level < 9
        if is_heading:
            sections.append({"title": text, "paragraphs": []})
        else:
            sections[-1]["paragraphs"].append(text)
    out = [s for s in sections if s["paragraphs"] or s["title"] != "(before first heading)"]
    COVERAGE.clear()
    COVERAGE.update({"format": "docx", "read": "body paragraphs, tracked insertions",
                     "skipped": f"table cells ({len(table_paras)} paragraphs), footnotes, endnotes, "
                                f"headers, footers, tracked deletions",
                     "heading_styles_resolved": sorted(styles)[:12]})
    return out


def read_text(path: Path):
    text = path.read_text(encoding="utf-8")
    sections = [{"title": "(before first heading)", "paragraphs": []}]
    block: list[str] = []
    fence = None
    skipped = Counter()

    def flush():
        if block:
            sections[-1]["paragraphs"].append(" ".join(l.strip() for l in block))
            block.clear()

    def cells(line):
        row = line.strip().strip("|")
        return re.split(r"(?<!\\)\|", row)

    def table_start(index):
        if index + 1 >= len(lines) or "|" not in lines[index]:
            return False
        header, separator = cells(lines[index]), cells(lines[index + 1])
        return len(header) == len(separator) and len(header) > 1 and all(
            re.fullmatch(r"\s*:?-+:?\s*", c) for c in separator)

    md = path.suffix.lower() in (".md", ".markdown")
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if fence:
            skipped["code lines"] += 1
            if re.fullmatch(r" {0,3}" + re.escape(fence[0]) + "{" + str(fence[1]) + r",}[ \t]*", line):
                fence = None
            i += 1
            continue
        opening = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line) if md else None
        if opening and (opening.group(1)[0] != "`" or "`" not in opening.group(2)):
            flush()
            fence = (opening.group(1)[0], len(opening.group(1)))
            skipped["code lines"] += 1
            i += 1
            continue
        if md and re.match(r"^ {0,3}\[\^[^\]]+\]:", line):
            flush()
            skipped["footnote lines"] += 1
            i += 1
            while i < len(lines) and (not lines[i].strip() or re.match(r"^(?: {4}|\t)", lines[i])):
                skipped["footnote lines"] += 1
                i += 1
            continue
        if md and table_start(i):
            flush()
            skipped["table lines"] += 2
            i += 2
            while i < len(lines) and lines[i].strip() and not re.match(
                    r"^ {0,3}(?:#|>|`{3}|~{3}|\[\^|[-+*]\s|\d+[.)]\s)", lines[i]):
                skipped["table lines"] += 1
                i += 1
            continue
        heading = re.match(r"^ {0,3}(#{1,6})(?:\s+(.*)|$)", line) if md else None
        if heading:
            flush()
            title = re.sub(r"\s+#+\s*$", "", heading.group(2) or "").strip()
            sections.append({"title": title, "paragraphs": []})
        elif not line.strip():
            flush()
        else:
            block.append(line)
        i += 1
    flush()
    COVERAGE.clear()
    COVERAGE.update({"format": "markdown" if md else "plain text",
                     "read": "prose paragraphs" + (", headings from '#' lines" if md else ""),
                     "skipped": ", ".join(f"{v} {k}" for k, v in skipped.items()) or "nothing",
                     "unclosed_code_fence": bool(fence),
                     "markdown_profile": "ATX headings, fenced code, pipe tables, indented footnote continuations" if md else None})
    return [s for s in sections if s["paragraphs"] or s["title"] != "(before first heading)"]


def sentences(par: str):
    protected = par
    for ab in ABBREV:
        protected = re.sub(r"(?<![\w])" + re.escape(ab), lambda m: m.group(0).replace(".", "\u0000"),
                           protected, flags=re.I)
    # A few abbreviations can also end a sentence. Re-open those before a capitalized
    # word of three or more letters; single letters and further abbreviations stay masked.
    for ab in TERMINAL_ABBREV:
        protected = protected.replace(ab.replace(".", "\u0000"), ab.replace(".", "\u0001"))
    protected = re.sub(r"\u0001(\s+)(?=[A-ZÄÖÜ][a-zäöüß]{2,})", lambda m: "." + m.group(1), protected)
    protected = protected.replace("\u0001", "\u0000")
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ\"„“(\[])", protected)
    out = []
    for s in parts:
        s = s.replace("\u0000", ".").replace("\u0001", ".").strip()
        if s:
            out.append(s)
    return out


def detect_lang(text: str) -> str:
    words = re.findall(r"[a-zäöüß]+", text.lower())
    de = sum(words.count(w) for w in ["der", "die", "und", "nicht", "ist", "mit", "für", "wird"])
    en = sum(words.count(w) for w in ["the", "and", "of", "to", "is", "that", "with", "for"])
    return "de" if de > en else "en"


def starts_with(sentence: str, markers) -> str | None:
    low = sentence.lower().lstrip("\"„“(")
    for m in markers:
        if low.startswith(m) and (len(low) == len(m) or not low[len(m)].isalpha()):
            return m
    return None


def scan(sections, lang: str | None, terms: list[list[str]]):
    full = "\n\n".join(p for s in sections for p in s["paragraphs"])
    lang = lang or detect_lang(full)
    report = {"lang": lang, "sections": len(sections),
              "paragraphs": sum(len(s["paragraphs"]) for s in sections), "words": len(full.split())}
    flags = []

    openers, closers, signposts = defaultdict(list), [], []
    all_sents = []
    for si, s in enumerate(sections):
        sents_by_par = [sentences(p) for p in s["paragraphs"]]
        flat = [x for ps in sents_by_par for x in ps]
        all_sents += [(si, x) for x in flat]
        if flat:
            key = " ".join(re.findall(r"[\wäöüß']+", flat[0].lower())[:3])
            openers[key].append(s["title"])
            end = starts_with(flat[-1], SUMMARY[lang])
            if end:
                closers.append({"section": s["title"], "marker": end})
        for x in flat:
            if SIGNPOST.search(x):
                signposts.append({"section": s["title"], "sentence": x[:100]})
    rep_open = {k: v for k, v in openers.items() if len(v) >= 3}
    report["openers_repeated"] = rep_open
    report["closers_summary"] = closers
    report["signposting_listed"] = signposts
    sec_with_text = sum(1 for s in sections if s["paragraphs"])
    if len(closers) >= 3:  # SKILL.md: a formula closing three or more sections counts as a cluster
        flags.append(f"{len(closers)} of {sec_with_text} sections end on a summary formula")
    if rep_open:
        flags.append(f"section openers repeated: {', '.join(rep_open)}")

    trans = Counter()
    for _, x in all_sents:
        m = starts_with(x, TRANSITIONS[lang])
        if m:
            trans[m] += 1
    share = sum(trans.values()) / max(len(all_sents), 1)
    report["transitions"] = {"sentences": len(all_sents), "opening_with_transition": sum(trans.values()),
                             "share": round(share, 3), "by_marker": dict(trans.most_common())}
    if share > 0.15 and sum(trans.values()) >= 3:
        flags.append(f"{share:.0%} of sentences open with a stacked transition (heuristic threshold 15 %)")

    tells = []
    for si, s in enumerate(sections):
        for pi, p in enumerate(s["paragraphs"]):
            for rx in TELLS[lang]:
                for m in re.finditer(rx, p, re.I):
                    tells.append({"section": s["title"], "paragraph": pi + 1, "match": m.group(0)[:80]})
    report["tells"] = tells

    dash_pars = []
    for s in sections:
        for pi, p in enumerate(s["paragraphs"]):
            em, sp_en = p.count("\u2014"), len(re.findall(r"\s\u2013\s", p))
            if em or (lang == "de" and sp_en > 1) or (lang == "en" and sp_en):
                dash_pars.append({"section": s["title"], "paragraph": pi + 1, "em_dash": em, "spaced_en_dash": sp_en})
    report["dash_paragraphs"] = dash_pars

    uniform = []
    for s in sections:
        lens = [len(p.split()) for p in s["paragraphs"]]
        if len(lens) >= 4 and statistics.mean(lens) > 0:
            cv = statistics.pstdev(lens) / statistics.mean(lens)
            if cv < 0.2:
                uniform.append({"section": s["title"], "paragraph_words": lens, "cv": round(cv, 2)})
    report["uniform_sections"] = uniform

    low = full.lower()
    words = Counter(re.findall(r"[a-zäöüß]+(?:-[a-zäöüß]+)*", low))
    spelling = []
    for us, uk in US_UK:
        a = sum(c for w, c in words.items() if w.startswith(us))
        b = sum(c for w, c in words.items() if w.startswith(uk))
        if a and b:
            spelling.append({"pair": f"{us}* / {uk}*", "counts": [a, b]})
    stems = defaultdict(Counter)
    for w, c in words.items():
        m = re.match(r"^(\w{3,})i([sz])(e|es|ed|ing|ation|ations)$", w)
        if m and w not in ("size", "seize", "prize", "raise", "rise", "wise", "otherwise", "precise", "concise", "advise", "revise", "exercise", "surprise", "promise", "premise", "expertise", "compromise", "enterprise", "franchise", "merchandise", "supervise", "televise", "improvise"):
            stems[m.group(1) + "i_" + m.group(3)][m.group(2)] += c
    for stem, cnt in stems.items():
        if cnt["s"] and cnt["z"]:
            spelling.append({"pair": stem.replace("_", "z/s"), "counts": [cnt["z"], cnt["s"]]})
    report["spelling_variants"] = spelling

    hyph = []
    for w, c in words.items():
        if "-" in w and w.count("-") == 1:
            a, b = w.split("-")
            spaced, closed = f"{a} {b}", f"{a}{b}"
            n_sp = len(re.findall(rf"\b{re.escape(spaced)}\b", low))
            n_cl = words.get(closed, 0)
            if n_sp or n_cl:
                hyph.append({"forms": [w, spaced, closed], "counts": [c, n_sp, n_cl]})
    report["hyphenation_variants"] = hyph

    term_hits = []
    for forms in terms:
        counts = [len(re.findall(rf"(?<![\w-]){re.escape(f.lower())}(?![\w-])", low)) for f in forms]
        if sum(1 for c in counts if c) > 1 or (counts and counts[0] == 0 and any(counts[1:])):
            term_hits.append({"preferred": forms[0], "forms": forms, "counts": counts})
    report["term_variants"] = term_hits
    if spelling or hyph or term_hits:
        flags.append("spelling, hyphenation or term variants present (check against the document's choice)")

    acr = []
    for a in sorted(set(re.findall(r"(?<![\w-])([A-Z]{2,})(?![\w])", full))):
        first = re.search(rf"(?<![\w-]){a}(?![\w])", full).start()
        define = re.search(rf"\(\s*{a}\s*\)", full)
        if not define:
            acr.append({"acronym": a, "status": "never defined in parentheses"})
        elif define.start() > first + len(a) + 3:
            acr.append({"acronym": a, "status": "used before its definition"})
    report["acronyms"] = acr
    report["coverage"] = dict(COVERAGE)
    report["flags"] = flags
    return report


def render(r: dict) -> str:
    cov = r.get("coverage", {})
    out = [f"longform_scan  lang={r['lang']}  sections={r['sections']}  paragraphs={r['paragraphs']}  words={r['words']}",
           f"read: {cov.get('read', '?')} ({cov.get('format', '?')})  |  not read: {cov.get('skipped', '?')}",
           "Candidates to read, not verdicts. Signposting is conventional and only listed.",
           "Thresholds are uncalibrated heuristics: they select passages to read, not edits to make."]
    out += [f"  FLAG  {f}" for f in r["flags"]] or ["  no flags"]
    sections = [("openers_repeated", "repeated section openers"), ("closers_summary", "sections ending on a summary formula"),
                ("signposting_listed", "signposting (keep unless it only repeats)"), ("tells", "strong-tell phrases"),
                ("dash_paragraphs", "paragraphs with dashes"), ("uniform_sections", "uniform paragraph lengths"),
                ("spelling_variants", "spelling variants"), ("hyphenation_variants", "hyphenation variants"),
                ("term_variants", "term variants (--terms)"), ("acronyms", "acronyms")]
    for key, label in sections:
        val = r.get(key)
        if val:
            out.append(f"\n{label}:")
            items = val.items() if isinstance(val, dict) else enumerate(val, 1)
            for k, v in items:
                out.append(f"  {k}: {json.dumps(v, ensure_ascii=False)}")
    t = r["transitions"]
    out.append(f"\ntransitions: {t['opening_with_transition']} of {t['sentences']} sentences ({t['share']:.0%}) {t['by_marker']}")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("file")
    ap.add_argument("--terms", help="one term per line: preferred | variant | variant")
    ap.add_argument("--lang", choices=["de", "en"])
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    path = Path(args.file)
    try:
        secs = read_docx(path) if path.suffix.lower() == ".docx" else read_text(path)
        terms = []
        if args.terms:
            for line in Path(args.terms).read_text(encoding="utf-8").splitlines():
                forms = [f.strip() for f in line.split("|") if f.strip()]
                if forms:
                    terms.append(forms)
    except (OSError, KeyError, zipfile.BadZipFile, ET.ParseError, UnicodeDecodeError) as exc:
        print(f"usage error: {exc}", file=sys.stderr)
        return 2
    result = scan(secs, args.lang, terms)
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else render(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
