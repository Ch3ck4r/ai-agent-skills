Parts of this README were generated with LLM-Agents

# Decision Help Brief

Explain the current plan and its open decisions to a reviewer who is new to the project. Set out the options, their consequences and dependencies, and any recommendation already recorded.

[Projects in the skill catalog](https://github.com/Ch3ck4r/ai-agent-skills#projects)

## What to provide

Provide the current plan and its sources. An optional project profile supplies local terms, labels and reviewer requirements.

## What you get

A version-linked brief with a section for each decision and a consolidated answer sheet. Decided items can be carried into the next revision.

## Example request

> Turn the open questions in this implementation plan into a brief for the steering group, with an answer sheet.

## Requirements

The brief checker needs Python 3.8 or later. When Git is available, it can identify the plan revision by commit.

## Installation

### Command line

From the target project, run the command for your agent with a GitHub CLI version that includes `gh skill install`. To install across your projects, change `--scope project` to `--scope user`.

**Codex**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Projects/decision-help-brief" --pin 2026-12-02-p1 --agent codex --scope project
```

**Claude Code**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Projects/decision-help-brief" --pin 2026-12-02-p1 --agent claude-code --scope project
```

### Install by prompt

Paste the prompt for your agent into a local session with access to the project and GitHub.

**Codex**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/decision-help-brief.zip> and install the complete `decision-help-brief/` folder under `.agents/skills/` for this project. Ask before replacing an existing copy. Verify that `.agents/skills/decision-help-brief/SKILL.md` exists and show its path.

**Claude Code**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/decision-help-brief.zip> and install the complete `decision-help-brief/` folder under `.claude/skills/` for this project. Ask before replacing an existing copy. Verify that `.claude/skills/decision-help-brief/SKILL.md` exists and show its path.

### Manual installation

Download [decision-help-brief.zip](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest/download/decision-help-brief.zip) from the latest release. Upload it in Claude’s skill manager, or extract the complete `decision-help-brief/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code.

For CLI installation from an extracted folder, see the [repository installation guide](https://github.com/Ch3ck4r/ai-agent-skills#installation).

## References

[Workflow](SKILL.md) · [Optional project profile](assets/profile-template.json)

## License

[MIT license](LICENSE).
