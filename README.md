# Agent Skills

Thirteen workflows for Claude and Codex. Each skill has its own instructions, examples and installation package. Open a skill below to see when to use it and what to provide.

## Academic Studying

| Skill | Use it to |
|---|---|
| [Exam Preparation & Summary Sheets](skills/Academic/Academic%20Studying/exam-preparation-summary-sheets/README.md) | Build study notes and check their course coverage. |
| [Past Exam Solutions](skills/Academic/Academic%20Studying/past-exam-solutions/README.md) | Work through exam papers and verify each subtask. |

## Academic Writing

| Skill | Use it to |
|---|---|
| [Source Claim Check](skills/Academic/Academic%20Writing/source-claim-check/README.md) | Verify claims, quotations and cited source passages. |
| [Literature Database Run](skills/Academic/Academic%20Writing/litreview-database-run/README.md) | Run a literature search from export through screening. |
| [Zotero Document Integration - Citation Manager](skills/Academic/Academic%20Writing/zotero-document-integration-citation-manager/README.md) | Reconcile document citations and inspect Zotero fields. |
| [Academic Literature Review Support](skills/Academic/Academic%20Writing/academic-literature-review-support/README.md) | Plan a literature review and check academic drafts. |

## Projects

| Skill | Use it to |
|---|---|
| [Project Glossary](skills/Projects/project-glossary/README.md) | Define project terms and find inconsistent usage. |
| [Decision Help Brief](skills/Projects/decision-help-brief/README.md) | Explain open decisions and prepare an answer sheet. |
| [Build Project Map](skills/Projects/build-project-map/README.md) | Map project files, entry points and coverage. |
| [Project Handover](skills/Projects/project-handover/README.md) | Maintain a versioned handover across work sessions. |

## Writing

| Skill | Use it to |
|---|---|
| [Adjusted Text Humanizer](skills/Writing/adjusted-text-humanizer/README.md) | Edit English and German prose while preserving claims. |
| [Word Redline](skills/Writing/word-redline/README.md) | Apply and verify tracked edits in Word documents. |

## Presentations

| Skill | Use it to |
|---|---|
| [PowerPoint Presentation Workflow](skills/Presentations/pptx-presentation-workflow/README.md) | Plan, build and review a PowerPoint presentation. |

## Installation

Download a single ZIP from the [latest release](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest). Upload it in Claude’s skill manager, or extract its one skill folder under `.claude/skills/` for Claude Code or `.agents/skills/` for Codex. When copying from this repository, copy the folder containing `SKILL.md`. The individual READMEs describe inputs, examples and dependencies.

## Repository checks

From the repository root, run `python -B tools/validate_skills.py` with Python 3.10+ and PyYAML. Each skill is checked in its category folder. An optional private list of excluded terms can be supplied through `SKILLS_PRIVATE_TERMS_FILE`, pointing to a UTF-8 file outside the repository with one term per line.

## License

[MIT license](LICENSE). The Adjusted Text Humanizer includes [source acknowledgments](skills/Writing/adjusted-text-humanizer/NOTICE).

Parts of this README were generated with AI assistance.
