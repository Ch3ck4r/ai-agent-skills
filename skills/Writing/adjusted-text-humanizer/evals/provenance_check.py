#!/usr/bin/env python3
"""Provenance check: verbatim overlap between this skill and upstream texts.

Reports shared n-word sequences (default 6 and 8) between the shipped skill
files and any upstream files given on the command line. Tell phrases that are
the phenomenon itself (e.g. "I hope this helps") are removed from both sides
first, because quoting a tell is unavoidable.

Usage: python evals/provenance_check.py UPSTREAM_FILE [UPSTREAM_FILE ...] [--n 6 8]
Exit code 1 if any overlap of the largest n remains.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHIPPED = [ROOT / "SKILL.md", ROOT / "references" / "patterns-en.md", ROOT / "references" / "patterns-de.md",
           ROOT / "references" / "long-form.md"]
TELL_PHRASES = [
    "i hope this helps", "it is important to note that", "it's worth noting that", "not only x but also y",
    "not only but also", "not x but y", "let's dive in", "here's the thing", "at its core",
    "as of my last update", "as an ai language model", "in today's fast paced world", "at the end of the day",
    "the future looks bright", "signs of ai writing", "wikiproject ai cleanup", "certainly here's",
    "experts agree", "studies show", "plays a crucial role", "stands as a testament to", "marks a pivotal moment",
    "underscores the importance of", "serves as", "mistakes were made",
]


def tokens(text: str) -> list[str]:
    text = re.sub(r"```.*?```", " ", text, flags=re.S).lower()
    text = re.sub(r"[‘’]", "'", text)
    for phrase in TELL_PHRASES:
        text = text.replace(phrase, " ")
    return re.findall(r"[a-z0-9äöüß']+", text)


def shingles(words: list[str], n: int) -> set[str]:
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("upstream", nargs="+")
    ap.add_argument("--n", nargs="+", type=int, default=[6, 8])
    args = ap.parse_args()
    worst = 0
    for n in sorted(args.n):
        print(f"--- {n}-word sequences")
        for mine in SHIPPED:
            m = shingles(tokens(mine.read_text(encoding="utf-8")), n)
            for up in args.upstream:
                common = sorted(m & shingles(tokens(Path(up).read_text(encoding="utf-8")), n))
                if common:
                    if n == max(args.n):
                        worst += len(common)
                    print(f"{mine.name:18} ∩ {up}: {len(common)}")
                    for c in common:
                        print(f"      {c}")
    print("\nRESULT:", "no overlap at the largest n" if worst == 0 else f"{worst} overlap(s) at n={max(args.n)}")
    return 1 if worst else 0


if __name__ == "__main__":
    sys.exit(main())
