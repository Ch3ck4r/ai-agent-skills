# Source Claim Check

Check whether a passage supports the claim attached to its citation. The workflow distinguishes content support, exact quotations, page references and wording overlap.

## What to provide

Supply the cited draft, the available source files and the scope of the review. Identify the edition or version when page numbering differs.

## What you get

A list of findings tied to the claim, source passage and location, with corrections and unresolved source gaps. Automated text matches are assessed in context.

## Example request

> Check the claims and page numbers in section 2 against these PDFs. List passages that need a narrower claim.

## Installation and reference

Download `source-claim-check.zip` from the [release downloads](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest). For project-scoped installation, place the complete `source-claim-check/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code. In Claude’s skill manager, upload the individual ZIP.

[Workflow](SKILL.md) · [Word-sequence comparison](scripts/overlap.py) · [MIT license](LICENSE)

Parts of this README were generated with AI assistance.
