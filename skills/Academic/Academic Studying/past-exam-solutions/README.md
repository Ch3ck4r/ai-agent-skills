Parts of this README were generated with LLM-Agents

# Past Exam Solutions

Work through a past paper one subtask at a time. Match the method and notation to the course materials, use the marks to judge the depth required, and verify each answer.

[Academic Studying in the skill catalog](https://github.com/Ch3ck4r/ai-agent-skills#academic-studying)

## What to provide

Supply the paper, its diagrams or scans, the course materials and any marking scheme. Identify the year and paper version when comparing several papers.

## What you get

A worked answer for each numbered subtask, a check of the calculations and a record of unreadable or underspecified questions.

## Example request

> Solve this past paper using the lecture notation. Show the calculation for each numerical answer and flag unreadable symbols.

## Requirements

The bundled Word template uses Node.js and the `docx` package. The document-build guide includes alternatives. Scans and handwritten annotations require a way to inspect the original pages.

## Installation

### Command line

From the target project, run the command for your agent with a GitHub CLI version that includes `gh skill install`. To install across your projects, change `--scope project` to `--scope user`.

**Codex**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Academic/Academic Studying/past-exam-solutions" --pin 2026-12-02-p1 --agent codex --scope project
```

**Claude Code**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Academic/Academic Studying/past-exam-solutions" --pin 2026-12-02-p1 --agent claude-code --scope project
```

### Install by prompt

Paste the prompt for your agent into a local session with access to the project and GitHub.

**Codex**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/past-exam-solutions.zip> and install the complete `past-exam-solutions/` folder under `.agents/skills/` for this project. Ask before replacing an existing copy. Verify that `.agents/skills/past-exam-solutions/SKILL.md` exists and show its path.

**Claude Code**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/past-exam-solutions.zip> and install the complete `past-exam-solutions/` folder under `.claude/skills/` for this project. Ask before replacing an existing copy. Verify that `.claude/skills/past-exam-solutions/SKILL.md` exists and show its path.

### Manual installation

Download [past-exam-solutions.zip](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest/download/past-exam-solutions.zip) from the latest release. Upload it in Claude’s skill manager, or extract the complete `past-exam-solutions/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code.

For CLI installation from an extracted folder, see the [repository installation guide](https://github.com/Ch3ck4r/ai-agent-skills#installation).

## References

[Workflow](SKILL.md) · [Completeness criteria](references/completeness-contract.md)

## License

[MIT license](LICENSE).
