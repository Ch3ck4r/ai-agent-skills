Parts of this README were generated with AI assistance.

# Agent Skills

My personal workflows as platform-neutral Skills for Claude and Codex. Each Skill has its own instructions, examples and installation package (see links). 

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

## Installation

Download a single ZIP from the [latest release](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest). Upload it in Claude’s skill manager, or extract its one skill folder under `.claude/skills/` for Claude Code or `.agents/skills/` for Codex. When copying from this repository, copy the folder containing `SKILL.md`. The individual READMEs describe inputs, examples and dependencies.

### Command line

From the target project, run the example for your agent with a GitHub CLI version that includes `gh skill install`.

```sh
# Codex
gh skill install Ch3ck4r/ai-agent-skills "skills/Projects/project-glossary" --pin 2026-12-02-p1 --agent codex --scope project

# Claude Code
gh skill install Ch3ck4r/ai-agent-skills "skills/Academic/Academic Writing/source-claim-check" --pin 2026-12-02-p1 --agent claude-code --scope project
```

For another skill, use the repository folder containing its `SKILL.md`. The catalog links above point to each folder's README. Quote paths containing spaces, including the Academic categories. Use `--scope user` to install across your projects. [GitHub CLI reference](https://cli.github.com/manual/gh_skill_install)

For an extracted release ZIP, run the command from the target project and pass the path to the extracted skill folder. This example assumes `project-glossary/` is in the project root.

```sh
gh skill install ./project-glossary --from-local --all --agent codex --scope project
```

### Install by prompt

Paste this into a local Codex or Claude Code session with access to the project and GitHub. Replace the skill name to install a different skill.

> Install the `project-glossary` skill from https://github.com/Ch3ck4r/ai-agent-skills at release `2026-12-02-p1` for this project. Download the matching individual ZIP from that release and extract the complete skill folder, including its supporting files, into `.agents/skills/` for Codex or `.claude/skills/` for Claude Code. Ask before replacing an existing copy. Verify that the installed folder contains `SKILL.md` and show me its path.

## License

[MIT license](LICENSE). The Adjusted Text Humanizer Skill includes [source acknowledgments](skills/Writing/adjusted-text-humanizer/NOTICE).


