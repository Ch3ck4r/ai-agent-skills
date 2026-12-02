Parts of this README were generated with LLM-Agents

# Adjusted Text Humanizer

Edit or audit English and German prose in the author’s voice. Preserve factual claims, qualifications, citations and protected quotations.

[Writing in the skill catalog](https://github.com/Ch3ck4r/ai-agent-skills#writing)

## What to provide

Supply the text, target audience and desired editing depth. Include protected wording and length limits when they matter.

## What you get

A revised passage or a style audit, with edits assessed for meaning and evidence. The bundled evaluation set includes positive and negative examples.

## Example request

> Edit this paragraph for a project report. Keep every citation and qualification, and identify any changes that could affect its meaning.

## Requirements

The optional Python scripts compare source and revised text and flag patterns in longer drafts. You can also apply the editing guidance directly to a passage.

## Installation

### Command line

From the target project, run the command for your agent with a GitHub CLI version that includes `gh skill install`. To install across your projects, change `--scope project` to `--scope user`.

**Codex**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Writing/adjusted-text-humanizer" --pin 2026-12-02-p1 --agent codex --scope project
```

**Claude Code**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Writing/adjusted-text-humanizer" --pin 2026-12-02-p1 --agent claude-code --scope project
```

### Install by prompt

Paste the prompt for your agent into a local session with access to the project and GitHub.

**Codex**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/adjusted-text-humanizer.zip> and install the complete `adjusted-text-humanizer/` folder under `.agents/skills/` for this project. Ask before replacing an existing copy. Verify that `.agents/skills/adjusted-text-humanizer/SKILL.md` exists and show its path.

**Claude Code**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/adjusted-text-humanizer.zip> and install the complete `adjusted-text-humanizer/` folder under `.claude/skills/` for this project. Ask before replacing an existing copy. Verify that `.claude/skills/adjusted-text-humanizer/SKILL.md` exists and show its path.

### Manual installation

Download [adjusted-text-humanizer.zip](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest/download/adjusted-text-humanizer.zip) from the latest release. Upload it in Claude’s skill manager, or extract the complete `adjusted-text-humanizer/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code.

For CLI installation from an extracted folder, see the [repository installation guide](https://github.com/Ch3ck4r/ai-agent-skills#installation).

## References

[Workflow](SKILL.md) · [Development evaluations](evals/README.md)

## License

[MIT license](LICENSE). See the [source acknowledgments](NOTICE).
