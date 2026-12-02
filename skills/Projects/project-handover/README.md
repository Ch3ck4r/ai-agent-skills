Parts of this README were generated with LLM-Agents

# Project Handover

Keep a versioned handover so a person or agent can resume the project in another session. Link outstanding work to the files and decisions it depends on.

[Projects in the skill catalog](https://github.com/Ch3ck4r/ai-agent-skills#projects)

## What to provide

Supply the authoritative handover or project location, the work completed and any outstanding decisions. Identify any mirrors used by the project.

## What you get

A versioned handover with the current state, next actions and evidence. The helper checks the base revision before writing and supports reading the result back.

## Example request

> Update the handover after this work session. Preserve newer edits and link each open action to its supporting file.

## Requirements

The handover helper uses Python 3 and the standard library. The agent needs access to the project’s authoritative handover to save a new revision.

## Installation

### Command line

From the target project, run the command for your agent with a GitHub CLI version that includes `gh skill install`. To install across your projects, change `--scope project` to `--scope user`.

**Codex**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Projects/project-handover" --pin 2026-12-02-p1 --agent codex --scope project
```

**Claude Code**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Projects/project-handover" --pin 2026-12-02-p1 --agent claude-code --scope project
```

### Install by prompt

Paste the prompt for your agent into a local session with access to the project and GitHub.

**Codex**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/project-handover.zip> and install the complete `project-handover/` folder under `.agents/skills/` for this project. Ask before replacing an existing copy. Verify that `.agents/skills/project-handover/SKILL.md` exists and show its path.

**Claude Code**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/project-handover.zip> and install the complete `project-handover/` folder under `.claude/skills/` for this project. Ask before replacing an existing copy. Verify that `.claude/skills/project-handover/SKILL.md` exists and show its path.

### Manual installation

Download [project-handover.zip](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest/download/project-handover.zip) from the latest release. Upload it in Claude’s skill manager, or extract the complete `project-handover/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code.

For CLI installation from an extracted folder, see the [repository installation guide](https://github.com/Ch3ck4r/ai-agent-skills#installation).

## References

[Workflow](SKILL.md) · [Handover helper](scripts/handover.py)

## License

[MIT license](LICENSE).
