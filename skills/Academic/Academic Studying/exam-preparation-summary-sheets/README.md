Parts of this README were generated with LLM-Agents

# Exam Preparation & Summary Sheets

Build study notes across course slides, exercises and sample questions. Trace each topic to the teaching material and check coverage against the exam objectives.

[Academic Studying in the skill catalog](https://github.com/Ch3ck4r/ai-agent-skills#academic-studying)

## What to provide

Supply the exam scope, the current course materials and any sample questions. Include the permitted length or format if a summary sheet will be taken into the exam.

## What you get

A chapter-by-chapter study guide, worked examples and a coverage check that identifies objectives still missing evidence.

## Example request

> Build a four-page revision sheet from these slides and exercises. Show which learning objective each section covers.

## Requirements

Use a tool that can read the supplied course files. For Word output, the bundled template uses Node.js and the `docx` package. The workflow also covers Word, LibreOffice and other document tools.

## Installation

### Command line

From the target project, run the command for your agent with a GitHub CLI version that includes `gh skill install`. To install across your projects, change `--scope project` to `--scope user`.

**Codex**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Academic/Academic Studying/exam-preparation-summary-sheets" --pin 2026-12-02-p1 --agent codex --scope project
```

**Claude Code**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Academic/Academic Studying/exam-preparation-summary-sheets" --pin 2026-12-02-p1 --agent claude-code --scope project
```

### Install by prompt

Paste the prompt for your agent into a local session with access to the project and GitHub.

**Codex**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/exam-preparation-summary-sheets.zip> and install the complete `exam-preparation-summary-sheets/` folder under `.agents/skills/` for this project. Ask before replacing an existing copy. Verify that `.agents/skills/exam-preparation-summary-sheets/SKILL.md` exists and show its path.

**Claude Code**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/exam-preparation-summary-sheets.zip> and install the complete `exam-preparation-summary-sheets/` folder under `.claude/skills/` for this project. Ask before replacing an existing copy. Verify that `.claude/skills/exam-preparation-summary-sheets/SKILL.md` exists and show its path.

### Manual installation

Download [exam-preparation-summary-sheets.zip](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest/download/exam-preparation-summary-sheets.zip) from the latest release. Upload it in Claude’s skill manager, or extract the complete `exam-preparation-summary-sheets/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code.

For CLI installation from an extracted folder, see the [repository installation guide](https://github.com/Ch3ck4r/ai-agent-skills#installation).

## References

[Workflow](SKILL.md) · [Coverage audit](references/coverage-audit.md)

## License

[MIT license](LICENSE).
