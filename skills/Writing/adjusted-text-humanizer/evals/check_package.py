#!/usr/bin/env python3
"""Static cross-check of the humanizer skill package.

Checks: frontmatter and limits, single SKILL.md, file links, word budget,
pattern-ID consistency across SKILL.md and both reference files, portability
(no platform-specific tool names), a self-lint (the skill's own prose must not
contain the strong tells it removes), German typography in the German module,
and a SHA-256 manifest. Run from anywhere: python evals/check_package.py
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "SKILL.md"
REFS = {"de": ROOT / "references" / "patterns-de.md", "en": ROOT / "references" / "patterns-en.md"}
LONGFORM = ROOT / "references" / "long-form.md"
BUDGET_TARGET, BUDGET_HARD = 2500, 3400  # 3.0.3: raised by 100 words for the pasted-baseline and
                                         # excerpt-context rules, with headroom for the next change
ALLOWED_KEYS = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
PLATFORM_TOKENS = ["present_files", "str_replace", "create_file", "AskUserQuestion", "memory_read",
                   "memory_write", "bash_tool", "web_search", "TodoWrite", "/mnt/", "~/.claude", "~/.codex"]
STRONG_TELLS = {
    "en": [r"\bnot (?:just|only|merely)\b[^.]{0,80}\bbut\b", r"\bit'?s not\b[^.]{0,60}\bit'?s\b",
           r"here'?s the thing", r"let'?s dive", r"\bdelve", r"\btestament\b", r"\bpivotal\b",
           r"\bseamless", r"i hope this helps", r"the real question", r"at its core"],
    "de": [r"\bnicht nur\b[^.]{0,80}\bsondern\b", r"\bes geht nicht um\b", r"entscheidende rolle",
           r"in der heutigen", r"\bzeugnis\b", r"\beintauchen\b", r"\bnahtlos", r"\bganzheitlich",
           r"genau hier liegt"],
}

results: list[tuple[str, bool, str]] = []


def record(name: str, ok: bool, evidence: str = "") -> None:
    results.append((name, ok, evidence))


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def frontmatter(text: str, use_yaml: bool = True):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return None, text
    raw = m.group(1)
    body_start = m.end()
    try:
        if not use_yaml:
            raise ImportError("explicit standard-library fallback")
        import yaml  # optional
        data = yaml.safe_load(raw)
    except ImportError:
        data = {}
        for line in raw.splitlines():
            if re.match(r"^[a-z-]+:", line):
                k, _, v = line.partition(":")
                data[k.strip()] = v.strip()
        desc = re.search(r"description:\s*>-?\n((?:  .*\n?)+)", raw + "\n")
        if desc:
            data["description"] = " ".join(l.strip() for l in desc.group(1).splitlines())
        # nested mappings: metadata:\n  version: "x.y.z"
        for nested_match in re.finditer(r"^([a-z-]+):\s*$\n((?:[ \t]+\S.*\n?)+)", raw + "\n", re.M):
            nested = {}
            for line in nested_match.group(2).splitlines():
                if ":" in line:
                    k, _, v = line.strip().partition(":")
                    nested[k.strip()] = v.strip().strip('"\'')
            if nested:
                data[nested_match.group(1)] = nested
    return data, text[body_start:]


def prose_only(text: str) -> str:
    """Strip everything that is an example rather than the skill's own prose."""
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    text = re.sub(r"`[^`\n]*`", " ", text)
    text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith(">") and not l.startswith("|"))
    text = re.sub(r"„[^“]*“|“[^”]*”|\"[^\"\n]*\"|‚[^‘]*‘", " ", text)
    return text


def main() -> int:
    skill_text = read(SKILL)
    fm, body = frontmatter(skill_text)
    record("frontmatter present", fm is not None)
    fm = fm or {}
    record("frontmatter keys allowed", set(fm) <= ALLOWED_KEYS, f"keys={sorted(fm)}")
    name = str(fm.get("name", ""))
    record("name kebab-case, <=64, equals folder", bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name))
           and len(name) <= 64 and name == ROOT.name, f"name={name} folder={ROOT.name}")
    desc = str(fm.get("description", ""))
    record("description <=1024 chars, no angle brackets", 0 < len(desc) <= 1024 and "<" not in desc
           and ">" not in desc, f"{len(desc)} chars")
    version = str((fm.get("metadata") or {}).get("version", "")) if isinstance(fm.get("metadata"), dict) else ""
    record("metadata.version is semver", bool(re.fullmatch(r"\d+\.\d+\.\d+", version)), version)

    skill_mds = [p for p in ROOT.rglob("SKILL.md") if "evals" not in p.relative_to(ROOT).parts[:1]]
    record("exactly one SKILL.md outside evals/", len(skill_mds) == 1, str(len(skill_mds)))

    words = len(body.split())
    record(f"SKILL.md body <= {BUDGET_HARD} words (target {BUDGET_TARGET})", words <= BUDGET_HARD,
           f"{words} words" + ("" if words <= BUDGET_TARGET else f", {words - BUDGET_TARGET} over target"))

    linked = set(re.findall(r"`((?:references|scripts)/[\w./-]+)`", body))
    missing = sorted(l for l in linked if not (ROOT / l).exists())
    record("all referenced files exist", not missing, f"linked={sorted(linked)} missing={missing}")

    ids_skill = set(re.findall(r"\*\*([SIF]\d{1,2})\b", body))
    expected = {f"S{i}" for i in range(1, 8)} | {f"I{i}" for i in range(1, 12)} | {f"F{i}" for i in range(1, 7)}
    record("SKILL.md defines S1-S7, I1-I11, F1-F6", ids_skill == expected,
           f"missing={sorted(expected - ids_skill)} extra={sorted(ids_skill - expected)}")
    used = set(re.findall(r"\b([SIF]\d{1,2})\b", body))
    record("SKILL.md references only defined IDs", used <= expected, f"undefined={sorted(used - expected)}")
    for lang, path in REFS.items():
        ref = read(path)
        ref_s = set(re.findall(r"^### (S\d)\b", ref, re.M))
        ref_i = set(re.findall(r"\*\*(I\d{1,2})\b", ref))
        want_s = {f"S{i}" for i in range(1, 8)}
        want_i = {f"I{i}" for i in range(1, 12)}
        record(f"patterns-{lang}.md covers every S and I ID", ref_s == want_s and ref_i == want_i,
               f"S missing={sorted(want_s - ref_s)} I missing={sorted(want_i - ref_i)}")
        stray = set(re.findall(r"\b([SIF]\d{1,2})\b", ref)) - expected
        record(f"patterns-{lang}.md uses no undefined IDs", not stray, f"{sorted(stray)}")

    prose_files = [SKILL, *REFS.values(), LONGFORM]
    shipped = [*prose_files, ROOT / "scripts" / "rewrite_check.py", ROOT / "scripts" / "longform_scan.py",
               ROOT / "NOTICE", ROOT / "LICENSE"]
    record("NOTICE present", (ROOT / "NOTICE").exists())
    record("LICENSE present", (ROOT / "LICENSE").exists())
    stray_lf = set(re.findall(r"\b([SIF]\d{1,2})\b", read(LONGFORM))) - expected
    record("long-form.md uses no undefined IDs", not stray_lf, f"{sorted(stray_lf)}")
    hits = [(p.name, t) for p in prose_files for t in PLATFORM_TOKENS if t in read(p)]
    record("portable: no platform-specific tool names", not hits, str(hits))

    lint_hits = []
    for p in prose_files:
        prose = prose_only(read(p))
        if "\u2014" in prose:
            lint_hits.append((p.name, "em dash in own prose"))
        for lang, patterns in STRONG_TELLS.items():
            for rx in patterns:
                for m in re.finditer(rx, prose, re.I):
                    lint_hits.append((p.name, m.group(0)))
    record("self-lint: own prose free of strong tells and em dashes", not lint_hits, str(lint_hits))

    de_prose = prose_only(read(REFS["de"]))
    no_code = re.sub(r"`[^`\n]*`", " ", read(REFS["de"]))
    # German closes with U+201C; U+201D and straight quotes never occur in correct German prose
    eng_quotes = re.findall(r".{0,20}[\u201d\"].{0,20}", no_code)
    record("patterns-de.md: no English quotation marks in German prose", not eng_quotes, str(eng_quotes[:3]))
    record("patterns-de.md: no spaced hyphen as dash in prose", not re.search(r"\w - \w", de_prose),
           str(re.findall(r".{10}\w - \w.{10}", de_prose)[:3]))

    print(f"{'RESULT':6}  CHECK")
    for name, ok, ev in results:
        print(f"{'PASS' if ok else 'FAIL':6}  {name}" + (f"  [{ev}]" if ev else ""))
    failed = sum(not ok for _, ok, _ in results)
    print(f"\n{len(results) - failed}/{len(results)} checks passed")

    print("\nSHA-256 manifest (shipped files)")
    for p in shipped:
        if not p.exists():
            continue  # missing runtime files are reported above, never a traceback
        data = p.read_bytes()
        print(f"{hashlib.sha256(data).hexdigest()}  {len(data):>6} B  {p.relative_to(ROOT)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
