Parts of this README were generated with LLM-Agents

# Literature Database Run

Run a targeted literature search from export through screening. Keep a separate record for each database, then reconcile duplicates, decisions and counts across the review.

[Academic Writing in the skill catalog](https://github.com/Ch3ck4r/ai-agent-skills#academic-writing)

## What to provide

Supply the database and search protocol, available exports and any earlier run registers. The included templates let a new run begin from a recorded state.

## What you get

A reproducible search and export record, deduplicated and screened records, a selection register and reconciliation of counts or imports.

## Example request

> Resume this database run from the export. Reconcile duplicates with the previous register and show the screening counts.

## Requirements

A live search needs access to the chosen database. An existing export is enough to resume at screening. The run validator uses Python and the standard library.

## Installation

### Command line

From the target project, run the command for your agent with a GitHub CLI version that includes `gh skill install`. To install across your projects, change `--scope project` to `--scope user`.

**Codex**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Academic/Academic Writing/litreview-database-run" --pin 2026-12-02-p1 --agent codex --scope project
```

**Claude Code**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Academic/Academic Writing/litreview-database-run" --pin 2026-12-02-p1 --agent claude-code --scope project
```

### Install by prompt

Paste the prompt for your agent into a local session with access to the project and GitHub.

**Codex**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/litreview-database-run.zip> and install the complete `litreview-database-run/` folder under `.agents/skills/` for this project. Ask before replacing an existing copy. Verify that `.agents/skills/litreview-database-run/SKILL.md` exists and show its path.

**Claude Code**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/litreview-database-run.zip> and install the complete `litreview-database-run/` folder under `.claude/skills/` for this project. Ask before replacing an existing copy. Verify that `.claude/skills/litreview-database-run/SKILL.md` exists and show its path.

### Manual installation

Download [litreview-database-run.zip](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest/download/litreview-database-run.zip) from the latest release. Upload it in Claude’s skill manager, or extract the complete `litreview-database-run/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code.

For CLI installation from an extracted folder, see the [repository installation guide](https://github.com/Ch3ck4r/ai-agent-skills#installation).

## References

[Workflow](SKILL.md) · [Run kit](assets/run-kit/README.md)

## License

[MIT license](LICENSE).
