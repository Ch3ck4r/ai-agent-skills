Parts of this README were generated with LLM-Agents

# Project Glossary

Define the terms a project uses across its files and trace each definition to a decision or source. Flag competing names and cases where the same word refers to different things.

[Projects in the skill catalog](https://github.com/Ch3ck4r/ai-agent-skills#projects)

## What to provide

Supply the governing documents, existing terminology and any recorded decisions. Identify which documents the glossary should cover.

## What you get

A project glossary, a CSV of variants to check and a report of terms that need a decision or a document change.

## Example request

> Build a glossary from this specification and decision log. Flag terms whose meaning differs between the two files.

## Requirements

The terminology checker uses Python 3 and the standard library.

## Installation

### Command line

From the target project, run the command for your agent with a GitHub CLI version that includes `gh skill install`. To install across your projects, change `--scope project` to `--scope user`.

**Codex**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Projects/project-glossary" --pin 2026-12-02-p1 --agent codex --scope project
```

**Claude Code**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Projects/project-glossary" --pin 2026-12-02-p1 --agent claude-code --scope project
```

### Install by prompt

Paste the prompt for your agent into a local session with access to the project and GitHub.

**Codex**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/project-glossary.zip> and install the complete `project-glossary/` folder under `.agents/skills/` for this project. Ask before replacing an existing copy. Verify that `.agents/skills/project-glossary/SKILL.md` exists and show its path.

**Claude Code**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/project-glossary.zip> and install the complete `project-glossary/` folder under `.claude/skills/` for this project. Ask before replacing an existing copy. Verify that `.claude/skills/project-glossary/SKILL.md` exists and show its path.

### Manual installation

Download [project-glossary.zip](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest/download/project-glossary.zip) from the latest release. Upload it in Claude’s skill manager, or extract the complete `project-glossary/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code.

For CLI installation from an extracted folder, see the [repository installation guide](https://github.com/Ch3ck4r/ai-agent-skills#installation).

## References

[Workflow](SKILL.md) · [Terminology checker](scripts/term_check.py)

## License

[MIT license](LICENSE).
