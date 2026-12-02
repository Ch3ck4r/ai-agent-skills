Parts of this README were generated with LLM-Agents

# Academic Literature Review Support

Plan a scoping or systematic review and check academic drafts. The workflow draws on companion skills for database searches, source verification and tracked Word edits.

[Academic Writing in the skill catalog](https://github.com/Ch3ck4r/ai-agent-skills#academic-writing)

## What to provide

Provide the research question, protocol or draft and specify the current task. Include the source corpus for a claim check and the original DOCX for tracked editing.

## What you get

Depending on the task, a review protocol, documented methodological decisions, a source audit or a draft with reviewable changes.

## Example request

> Review the inclusion criteria for this scoping review. Identify ambiguous cases and show how revised criteria would classify them.

## Requirements

The protocol and source files support the method work. For searches, source checks and Word edits, the workflow identifies the relevant companion skills and gives manual alternatives.

## Installation

### Command line

From the target project, run the command for your agent with a GitHub CLI version that includes `gh skill install`. To install across your projects, change `--scope project` to `--scope user`.

**Codex**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Academic/Academic Writing/academic-literature-review-support" --pin 2026-12-02-p1 --agent codex --scope project
```

**Claude Code**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Academic/Academic Writing/academic-literature-review-support" --pin 2026-12-02-p1 --agent claude-code --scope project
```

### Install by prompt

Paste the prompt for your agent into a local session with access to the project and GitHub.

**Codex**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/academic-literature-review-support.zip> and install the complete `academic-literature-review-support/` folder under `.agents/skills/` for this project. Ask before replacing an existing copy. Verify that `.agents/skills/academic-literature-review-support/SKILL.md` exists and show its path.

**Claude Code**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/academic-literature-review-support.zip> and install the complete `academic-literature-review-support/` folder under `.claude/skills/` for this project. Ask before replacing an existing copy. Verify that `.claude/skills/academic-literature-review-support/SKILL.md` exists and show its path.

### Manual installation

Download [academic-literature-review-support.zip](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest/download/academic-literature-review-support.zip) from the latest release. Upload it in Claude’s skill manager, or extract the complete `academic-literature-review-support/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code.

For CLI installation from an extracted folder, see the [repository installation guide](https://github.com/Ch3ck4r/ai-agent-skills#installation).

## References

[Workflow](SKILL.md) · [Review methodology](references/litreview-methodology.md)

## License

[MIT license](LICENSE).
