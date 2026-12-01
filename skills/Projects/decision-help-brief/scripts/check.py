#!/usr/bin/env python3
"""Check a decision help brief against its plan and the project profile.

Usage:
    python3 check.py [--profile PROFILE] [--root PROJECT_FOLDER] [--before OLD_BRIEF]
                     [--language en|de] PLAN BRIEF
    python3 check.py --stamp PLAN

Checked:
- Every ID from the item rows of the plan has exactly one ### section and
  exactly one row in the answer sheet; the brief names no ID the plan lacks.
- Every internal link (#anchor) hits a heading, by GitHub's rules.
- No expression from "avoid"; expressions from "negated_only" only negated.
- Every open item has all required parts in the given order, a decided one
  only "Decided", the first and the last part ("In short" and "More").
- Every required note of the profile stands with the items that trigger it.
- With --before: no filled-in answer and no "Decided" mark of the old
  version is lost.
- The plan version in the head matches the plan: git commit or SHA-256
  (warning only).

Language: the standard labels exist in English and German. The language
comes from --language, else from the profile's "language", else from the
labels already in the brief, else from the plan, else English. Without
item types in the profile, they come from the plan: Q and P rows are the
English types, F and V rows the German ones. A profile can override every
label and every item type.

The profile comes from --profile, otherwise from decision-help-brief.json
(or the earlier name entscheidungshilfe.json) in the plan's folder. Only
with --root (the project folder from the given context) does the script
also search the folders above, up to that root and never beyond it.
Profile keys may be English or the earlier German ones. Without a profile,
the defaults apply.

--stamp prints the plan version for the head: the short hash of the last
commit if the plan is unchanged in git, otherwise sha256:<12 characters>.

Exit code 0: no findings. 1: findings. 2: call or profile error.
Needs only the standard library of Python 3.8 or newer; git is optional.
The earlier German option names --profil, --wurzel, --vorher and --stempel
still work.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

PROFILE_FILES = ("decision-help-brief.json", "entscheidungshilfe.json")

LABELS = {
    "en": {
        "answer_sheet": "Answer sheet",
        "answer_column": "Your answer",
        "plan_version": "Plan version",
        "decided": "Decided:",
        "parts": ["In short:", "What is this about?", "Why it matters:", "Options:",
                  "Recommendation:", "If nobody decides:", "How to answer:", "More:"],
        "parts_decided": ["In short:", "More:"],
    },
    "de": {
        "answer_sheet": "Antwortbogen",
        "answer_column": "Deine Antwort",
        "plan_version": "Plan-Stand",
        "decided": "Entschieden:",
        "parts": ["Kurz gesagt:", "Worum geht es?", "Warum ist das wichtig?", "Die Möglichkeiten:",
                  "Empfehlung:", "Wenn niemand entscheidet:", "So antwortest du:", "Mehr dazu:"],
        "parts_decided": ["Kurz gesagt:", "Mehr dazu:"],
    },
}

ITEM_TYPES = {
    "en": [{"prefix": "Q", "singular": "Open question", "table": "Open questions"},
           {"prefix": "P", "singular": "Change proposal", "table": "Change proposals"}],
    "de": [{"prefix": "F", "singular": "Offene Frage", "table": "Offene Fragen"},
           {"prefix": "V", "singular": "Änderungsvorschlag", "table": "Änderungsvorschläge"}],
}

MARKERS = {
    "de": ("## Antwortbogen", "**Kurz gesagt:**", "Plan-Stand `"),
    "en": ("## Answer sheet", "**In short:**", "Plan version `"),
}

LANGUAGE_NAMES = {"deutsch": "de", "german": "de", "englisch": "en", "english": "en"}

# Earlier German profile keys and their English names.
LEGACY_KEYS = {
    "profil": "profile", "projekt": "project", "sprache": "language", "anrede": "address",
    "muster": "pattern", "auswahl": "selection", "ziel": "target", "ersetze": "replace", "durch": "with",
    "titel": "title", "punktarten": "item_types", "praefix": "prefix", "einzahl": "singular",
    "tabelle": "table", "id_muster": "id_pattern", "zeilenmuster": "row_pattern", "spalten": "columns",
    "belege": "evidence", "blockiert": "blocks", "meilensteine": "milestones", "quellen": "sources",
    "datei": "file", "rolle": "role", "immer_lesen": "always_read", "verweise": "references",
    "antworten": "answers", "glossar": "glossary", "abschnitt": "section", "spalte_form": "term_column",
    "spalte_vermeiden": "avoid_column", "projektregeln": "project_rules", "beispielwerte": "sample_values",
    "ueberblick": "overview", "diagramm": "diagram", "aufruf": "invocation",
    "pflichthinweise": "required_notes", "wenn": "when", "satz": "sentence", "vermeiden": "avoid",
    "hinweis": "note", "nur_verneint": "negated_only", "verneinung": "negation", "beschriftungen": "labels",
    "antwortbogen": "answer_sheet", "antwortspalte": "answer_column", "planstand": "plan_version",
    "entschieden": "decided", "teile": "parts", "teile_entschieden": "parts_decided",
    "pruefungen": "checks", "pflichtteile": "required_parts",
}

FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
LINK = re.compile(r"\]\(#([^)\s]+)\)")
SEPARATOR = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")


class ProfileError(Exception):
    """The profile exists but cannot be used."""


# --- Profile --------------------------------------------------------------

def find_profile(plan: Path, root: Path | None = None) -> Path | None:
    """The profile in the plan's folder; with root also above it, at most up to root."""
    folder = plan.resolve().parent

    def in_folder(candidate: Path) -> Path | None:
        return next((candidate / name for name in PROFILE_FILES if (candidate / name).is_file()), None)

    if root is None:
        return in_folder(folder)
    limit = root.resolve()
    if folder != limit and limit not in folder.parents:
        raise ProfileError(f"{plan}: not inside the project folder {root}")
    for candidate in [folder, *folder.parents]:
        found = in_folder(candidate)
        if found:
            return found
        if candidate == limit:
            break
    return None


def modernize(value: object) -> object:
    """Rename the earlier German keys to English; an English key already present wins."""
    if isinstance(value, list):
        return [modernize(v) for v in value]
    if not isinstance(value, dict):
        return value
    out: dict = {}
    for key, val in value.items():
        if not key.startswith("_") and key not in LEGACY_KEYS:
            out[key] = modernize(val)
    for key, val in value.items():
        new = LEGACY_KEYS.get(key)
        if new and new not in out:
            out[new] = modernize(val)
    return out


def merge(base: dict, new: dict) -> None:
    for key, value in new.items():
        if key.startswith("_"):
            continue
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            merge(base[key], value)
        else:
            base[key] = value


def pattern_of(value: object, where: str) -> re.Pattern:
    if not isinstance(value, str) or not value:
        raise ProfileError(f"{where}: regular expression expected as text")
    try:
        return re.compile(value)
    except re.error as error:
        raise ProfileError(f"{where}: not a valid regular expression ({error})")


def text_of(value: object, where: str) -> str:
    if not isinstance(value, str) or not value:
        raise ProfileError(f"{where}: text expected")
    return value


def texts_of(value: object, where: str) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(t, str) and t for t in value):
        raise ProfileError(f"{where}: list of texts expected")
    return value


def entries_of(value: object, where: str) -> list[dict]:
    if not isinstance(value, list) or not all(isinstance(e, dict) for e in value):
        raise ProfileError(f"{where}: list of objects expected")
    return value


def read_profile(path: Path | None) -> dict:
    """The profile's data with English keys; empty without a profile."""
    if path is None:
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, ValueError) as error:
        raise ProfileError(f"{path}: {error}")
    if not isinstance(data, dict):
        raise ProfileError(f"{path}: JSON object expected")
    return modernize(data)


def language_code(value: str) -> str:
    """'de', 'de-DE', 'Deutsch' -> 'de'; unknown codes stay as given (labels then default to English)."""
    value = value.strip().lower()
    return LANGUAGE_NAMES.get(value, value.replace("_", "-").split("-")[0])


def plan_language(plan_text: str) -> str | None:
    """Language of the standard item types the plan uses, if that is clear."""
    lines = [line for _, line in outside_code(plan_text.splitlines())]
    rows, tables = set(), set()
    for lang, kinds in ITEM_TYPES.items():
        row = re.compile(r"^\|\s*(?:" + "|".join(k["prefix"] for k in kinds) + r")\d+\s*\|")
        if any(row.match(line) for line in lines):
            rows.add(lang)
        names = tuple(k["table"] for k in kinds)
        if any(HEADING.match(line) and any(n in line for n in names) for line in lines):
            tables.add(lang)
    if len(rows) == 1 and (not tables or rows <= tables):
        return next(iter(rows))
    if len(tables) == 1 and (not rows or tables <= rows):
        return next(iter(tables))
    return None


def choose_language(forced: str | None, data: dict, plan_text: str, brief_text: str) -> str:
    if forced:
        return forced
    if isinstance(data.get("language"), str) and data["language"].strip():
        return language_code(data["language"])
    for lang in ("de", "en"):
        if any(marker in brief_text for marker in MARKERS[lang]):
            return lang
    return plan_language(plan_text) or "en"


def defaults(language: str, items: str) -> dict:
    base = language if language in LABELS else "en"
    kinds = items if items in ITEM_TYPES else base
    return {
        "plan": {"item_types": copy.deepcopy(ITEM_TYPES[kinds]), "row_pattern": r"^\|\s*({id})\s*\|"},
        "labels": copy.deepcopy(LABELS[base]),
        "avoid": [],
        "negated_only": [],
        "required_notes": [],
        "checks": {"required_parts": True, "required_notes": True},
    }


def rules(profile: dict) -> dict:
    """Check the profile and turn it into the rules of the check script."""
    plan = profile.get("plan")
    if not isinstance(plan, dict):
        raise ProfileError("plan: object expected")
    kinds = entries_of(plan.get("item_types"), "plan.item_types")
    if not kinds:
        raise ProfileError("plan.item_types: at least one item type needed")
    patterns, prefixes = [], []
    for number, kind in enumerate(kinds):
        where = f"plan.item_types[{number}]"
        if kind.get("id_pattern") is not None:
            own = kind["id_pattern"]
            pattern_of(own, where + ".id_pattern")
        else:
            prefix = text_of(kind.get("prefix"), where + ".prefix")
            prefixes.append(prefix)
            own = re.escape(prefix) + r"\d+"
        patterns.append(own)
    patterns.sort(key=len, reverse=True)
    ids = "(?:" + "|".join(patterns) + ")"

    row = text_of(plan.get("row_pattern"), "plan.row_pattern")
    if "{id}" not in row:
        raise ProfileError("plan.row_pattern: must contain {id}")
    row = row.replace("({id})", "{id}").replace("{id}", "(?P<id>" + ids + ")")

    b = profile.get("labels")
    if not isinstance(b, dict):
        raise ProfileError("labels: object expected")
    for name in ("answer_sheet", "answer_column", "plan_version", "decided"):
        text_of(b.get(name), "labels." + name)
    texts_of(b.get("parts"), "labels.parts")
    texts_of(b.get("parts_decided"), "labels.parts_decided")

    checks = profile.get("checks")
    if not isinstance(checks, dict) or not all(isinstance(w, bool) for w in checks.values()):
        raise ProfileError("checks: object with true/false expected")

    avoid = []
    for number, rule in enumerate(entries_of(profile.get("avoid"), "avoid")):
        where = f"avoid[{number}]"
        avoid.append((pattern_of(rule.get("pattern"), where + ".pattern"),
                      text_of(rule.get("note"), where + ".note")))
    negated = []
    for number, rule in enumerate(entries_of(profile.get("negated_only"), "negated_only")):
        where = f"negated_only[{number}]"
        negated.append((pattern_of(rule.get("pattern"), where + ".pattern"),
                        pattern_of(rule.get("negation"), where + ".negation"),
                        text_of(rule.get("note"), where + ".note")))
    notes = []
    for number, rule in enumerate(entries_of(profile.get("required_notes"), "required_notes")):
        where = f"required_notes[{number}]"
        columns = rule.get("columns")
        notes.append((pattern_of(rule.get("when"), where + ".when"),
                      pattern_of(columns, where + ".columns") if columns is not None else None,
                      text_of(rule.get("sentence"), where + ".sentence")))

    if prefixes and len(prefixes) == len(kinds):
        kind_name = (", ".join(p + "-" for p in prefixes[:-1]) + " or " if len(prefixes) > 1 else "")
        kind_name += prefixes[-1] + "- rows"
    else:
        kind_name = "item rows"
    return {
        "plan_row": pattern_of(row, "plan.row_pattern"),
        "sheet_row": re.compile(r"^\|\s*\[?(?P<id>" + ids + r")\]?"),
        "item": re.compile(r"^###\s+(?P<id>" + ids + r")\b"),
        "version": re.compile(re.escape(b["plan_version"]) + r" `((?:sha256:)?[0-9a-f]{7,64})`", re.I),
        "kind_name": kind_name,
        "b": b,
        "checks": checks,
        "avoid": avoid,
        "negated_only": negated,
        "required_notes": notes,
    }


def load_rules(data: dict, language: str, items: str | None = None) -> dict:
    profile = defaults(language, items or language)
    merge(profile, data)
    return rules(profile)


# --- Markdown -------------------------------------------------------------

def outside_code(lines: list[str]) -> list[tuple[int, str]]:
    """Lines outside code blocks, with their line number."""
    out, fence = [], None
    for number, line in enumerate(lines, 1):
        hit = FENCE.match(line)
        if hit:
            if fence is None:
                fence = hit.group(1)
            elif fence == hit.group(1):
                fence = None
            continue
        if fence is None:
            out.append((number, line))
    return out


def slug(heading: str) -> str:
    """Anchor of a heading by GitHub's rules."""
    heading = heading.replace("`", "").lower()
    kept = "".join(c for c in heading if c.isalnum() or c in "-_ ")
    return kept.replace(" ", "-")


def cells(line: str) -> list[str]:
    inner = line.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|") and not inner.endswith("\\|"):
        inner = inner[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", inner)]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def plan_items(plan_text: str, r: dict) -> dict[str, dict[str, str]]:
    """ID -> cells of its plan row (column name -> content), in plan order."""
    items: dict[str, dict[str, str]] = {}
    lines = outside_code(plan_text.splitlines())
    head: list[str] = []
    for index, (_, line) in enumerate(lines):
        following = lines[index + 1][1] if index + 1 < len(lines) else ""
        table = line.lstrip().startswith("|")
        if table and SEPARATOR.match(following):
            head = cells(line)
            continue
        hit = r["plan_row"].match(line)
        if hit and hit.group("id") not in items:
            values = cells(line) if table else [line]
            items[hit.group("id")] = {
                (head[i] if table and i < len(head) else str(i)): value
                for i, value in enumerate(values)
            }
    return items


def parse_brief(brief_text: str, r: dict) -> dict:
    """Anchors, sections per item and rows of the answer sheet."""
    lines = outside_code(brief_text.splitlines())
    anchors: dict[str, int] = {}
    count: dict[str, int] = {}
    section: dict[str, list[str]] = {}
    sheet: list[tuple[str, str | None]] = []
    answer_index: int | None = None
    in_sheet, current = False, None
    for index, (_, line) in enumerate(lines):
        heading = HEADING.match(line)
        if heading:
            base = slug(heading.group(2))
            seen = anchors.get(base, 0)
            anchors[base] = seen + 1
            if seen:
                anchors[f"{base}-{seen}"] = 1
            in_sheet = (heading.group(1) == "##"
                        and heading.group(2).startswith(r["b"]["answer_sheet"]))
            if in_sheet:
                answer_index = None
            item = r["item"].match(line)
            if item:
                iid = item.group("id")
                count[iid] = count.get(iid, 0) + 1
                current = iid if count[iid] == 1 else None
                if current:
                    section[iid] = []
            elif len(heading.group(1)) <= 3:
                current = None
            continue
        if current is not None:
            section[current].append(line)
        if in_sheet:
            following = lines[index + 1][1] if index + 1 < len(lines) else ""
            if line.lstrip().startswith("|") and SEPARATOR.match(following):
                head = cells(line)
                column = r["b"]["answer_column"]
                answer_index = head.index(column) if column in head else len(head) - 1
                continue
            hit = r["sheet_row"].match(line)
            if hit:
                values = cells(line)
                answer = None
                if answer_index is not None and answer_index < len(values):
                    answer = values[answer_index]
                sheet.append((hit.group("id"), answer))
    decided_mark = "**" + r["b"]["decided"] + "**"
    texts = {iid: "\n".join(z) for iid, z in section.items()}
    return {
        "lines": lines,
        "anchors": anchors,
        "count": count,
        "section": texts,
        "sheet": sheet,
        "decided": {iid for iid, t in texts.items() if decided_mark in t},
    }


# --- Plan version ---------------------------------------------------------

def git(folder: Path, *arguments: str) -> str:
    try:
        run = subprocess.run(["git", "-C", str(folder), *arguments],
                             capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return ""
    return run.stdout.strip()


def checksum(plan: Path) -> str:
    return hashlib.sha256(plan.read_bytes()).hexdigest()


def stamp(plan: Path) -> str:
    folder, name = plan.resolve().parent, plan.name
    short = git(folder, "log", "-1", "--format=%h", "--", name)
    if short and not git(folder, "status", "--porcelain", "--", name):
        return short
    return "sha256:" + checksum(plan)[:12]


def shallow_boundary(folder: Path, commit: str) -> bool:
    """Is the commit a boundary of a shallow clone (history behind it missing)?"""
    path = git(folder, "rev-parse", "--git-path", "shallow")
    if not path:
        return False
    file = Path(path) if Path(path).is_absolute() else folder / path
    try:
        return commit in file.read_text(encoding="ascii").split()
    except (OSError, UnicodeDecodeError):
        return False


def check_version(plan: Path, value: str, warnings: list[str], b: dict) -> None:
    if value.startswith("sha256:"):
        full = checksum(plan)
        if not full.startswith(value[len("sha256:"):]):
            warnings.append(f"Warning: {b['plan_version']} in the head is {value}, "
                            f"checksum of the plan sha256:{full[:12]}")
        return
    folder, name = plan.resolve().parent, plan.name
    short = git(folder, "log", "-1", "--format=%h", "--", name)
    full = git(folder, "log", "-1", "--format=%H", "--", name)
    if short and not full.startswith(value):
        message = f"Warning: {b['plan_version']} in the head is {value}, last plan commit {short}"
        if shallow_boundary(folder, full):
            message += " (shallow clone: history incomplete, result uncertain)"
        warnings.append(message)
    if short and git(folder, "status", "--porcelain", "--", name):
        warnings.append("Warning: the plan has changes that are not committed")


# --- Check ----------------------------------------------------------------

def required_parts(iid: str, section: str, b: dict, decided: bool) -> list[str]:
    findings = []
    if decided:
        wanted = [b["decided"]] + b["parts_decided"]
        forbidden = [t for t in b["parts"] if t not in b["parts_decided"]]
    else:
        wanted, forbidden = b["parts"], []
    places = []
    for part in wanted:
        place = section.find("**" + part + "**")
        if place < 0:
            findings.append(f"{iid}: part “{part}” missing")
        else:
            places.append(place)
    if places != sorted(places):
        findings.append(f"{iid}: parts not in the given order")
    for part in forbidden:
        if "**" + part + "**" in section:
            findings.append(f"{iid}: is decided but still contains “{part}”")
    return findings


def check(plan_text: str, brief_text: str, plan: Path, r: dict, before_text: str | None = None
          ) -> tuple[list[str], list[str], int]:
    findings: list[str] = []
    warnings: list[str] = []
    items = plan_items(plan_text, r)
    expected = list(items)
    if not expected:
        return [f"{plan}: no {r['kind_name']} found"], warnings, 0
    d = parse_brief(brief_text, r)
    sheet_ids = [iid for iid, _ in d["sheet"]]

    for iid in expected:
        if d["count"].get(iid, 0) != 1:
            findings.append(f"{iid}: {d['count'].get(iid, 0)} sections instead of 1")
        if sheet_ids.count(iid) != 1:
            findings.append(f"{iid}: {sheet_ids.count(iid)} rows in the answer sheet instead of 1")
    for iid in sorted(set(d["count"]) | set(sheet_ids)):
        if iid not in items:
            findings.append(f"{iid}: in the brief but not in the plan")

    for number, line in d["lines"]:
        for target in LINK.findall(line):
            if target not in d["anchors"]:
                findings.append(f"line {number}: link #{target} hits no heading")
        for pattern, note in r["avoid"]:
            if pattern.search(line):
                findings.append(f"line {number}: {note}")
        for pattern, negation, note in r["negated_only"]:
            if pattern.search(line) and not negation.search(line):
                findings.append(f"line {number}: {note}")

    b = r["b"]
    head = r["version"].search(brief_text)
    if head:
        check_version(plan, head.group(1), warnings, b)
    else:
        findings.append(f"head: “{b['plan_version']} `<hash>`” missing")

    if r["checks"].get("required_parts", True):
        for iid in expected:
            if iid in d["section"]:
                findings += required_parts(iid, d["section"][iid], b, iid in d["decided"])

    if r["checks"].get("required_notes", True):
        for when, columns, sentence in r["required_notes"]:
            for iid, values in items.items():
                if iid not in d["section"] or iid in d["decided"]:
                    continue
                content = [v for name, v in values.items() if columns is None or columns.search(name)]
                if any(when.search(v) for v in content) and sentence not in d["section"][iid]:
                    findings.append(f"{iid}: required note “{sentence}” missing")

    if before_text is not None:
        old = parse_brief(before_text, r)
        new_answers = {}
        for iid, answer in d["sheet"]:
            new_answers.setdefault(iid, answer)
        for iid, answer in old["sheet"]:
            if not answer:
                continue
            if iid not in items:
                warnings.append(f"Warning: {iid} had the answer “{answer}” but is no longer in the plan")
            elif (new_answers.get(iid) or "") != answer:
                findings.append(f"{iid}: answer “{answer}” from the earlier version is missing or changed")
        for iid in sorted(old["decided"]):
            if iid in items and iid not in d["decided"]:
                findings.append(f"{iid}: mark “{b['decided'].rstrip(':')}” of the earlier version is missing")
    return findings, warnings, len(expected)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        description="Check a decision help brief against its plan and the project profile.")
    parser.add_argument("--profile", "--profil", dest="profile", type=Path, help="project profile (JSON)")
    parser.add_argument("--root", "--wurzel", dest="root", type=Path, metavar="PROJECT_FOLDER",
                        help="project folder from the given context; the profile search never goes above it")
    parser.add_argument("--before", "--vorher", dest="before", type=Path,
                        help="earlier version whose answers must be kept")
    parser.add_argument("--language", choices=sorted(LABELS),
                        help="language of the standard labels (default: profile, then detected, else en)")
    parser.add_argument("--stamp", "--stempel", dest="stamp", type=Path, metavar="PLAN",
                        help="print only the plan version")
    parser.add_argument("files", nargs="*", type=Path, metavar="PLAN BRIEF")
    args = parser.parse_args(argv)

    if args.stamp is not None:
        if args.files or not args.stamp.is_file():
            parser.error("--stamp needs exactly one existing plan file")
        print(stamp(args.stamp))
        return 0
    if len(args.files) != 2:
        parser.error("give PLAN and BRIEF")
    plan, brief = args.files
    for file in [plan, brief] + ([args.before] if args.before else []):
        if not file.is_file():
            parser.error(f"{file}: file not found")
    if args.root is not None and not args.root.is_dir():
        parser.error(f"{args.root}: project folder not found")
    try:
        path = args.profile if args.profile is not None else find_profile(plan, args.root)
        if args.profile is not None and not path.is_file():
            raise ProfileError(f"{path}: file not found")
        plan_text, brief_text = read(plan), read(brief)
        before_text = read(args.before) if args.before else None
        data = read_profile(path)
        language = choose_language(args.language, data, plan_text, brief_text)
        r = load_rules(data, language, plan_language(plan_text))
        print(f"Profile: {path} (language: {language})" if path
              else f"Profile: none found, defaults (language: {language})", file=sys.stderr)
        findings, warnings, number = check(plan_text, brief_text, plan, r, before_text)
    except ProfileError as error:
        print(f"Profile error: {error}", file=sys.stderr)
        return 2
    except UnicodeDecodeError as error:
        print(f"Read error: file is not UTF-8 ({error})", file=sys.stderr)
        return 2
    for line in warnings + findings:
        print(line)
    print(f"{number} IDs in the plan, {len(findings)} findings")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
