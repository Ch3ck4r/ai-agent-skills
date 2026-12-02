Parts of this README were generated with LLM-Agents

# Word Redline

Apply tracked edits to a Word document and verify what readers will see when they accept or reject them. Protect earlier revisions, citation fields, links and comments.

[Writing in the skill catalog](https://github.com/Ch3ck4r/ai-agent-skills#writing)

## What to provide

Supply the original DOCX, change instructions, revision author and intended delivery target. The workflow includes checks for open files and intervening edits.

## What you get

A DOCX with tracked changes and a preservation check against the starting document. The report states which Word or PDF checks ran.

## Example request

> Apply the marked edits to a copy of this DOCX using tracked changes. Verify that rejecting them restores the original text.

## Requirements

The tracked-change helper needs Python 3 and `lxml`. Additional checks use a DOCX validator, Pandoc and LibreOffice where available.

## Installation

### Command line

From the target project, run the command for your agent with a GitHub CLI version that includes `gh skill install`. To install across your projects, change `--scope project` to `--scope user`.

**Codex**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Writing/word-redline" --pin 2026-12-02-p1 --agent codex --scope project
```

**Claude Code**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Writing/word-redline" --pin 2026-12-02-p1 --agent claude-code --scope project
```

### Install by prompt

Paste the prompt for your agent into a local session with access to the project and GitHub.

**Codex**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/word-redline.zip> and install the complete `word-redline/` folder under `.agents/skills/` for this project. Ask before replacing an existing copy. Verify that `.agents/skills/word-redline/SKILL.md` exists and show its path.

**Claude Code**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/word-redline.zip> and install the complete `word-redline/` folder under `.claude/skills/` for this project. Ask before replacing an existing copy. Verify that `.claude/skills/word-redline/SKILL.md` exists and show its path.

### Manual installation

Download [word-redline.zip](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest/download/word-redline.zip) from the latest release. Upload it in Claude’s skill manager, or extract the complete `word-redline/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code.

For CLI installation from an extracted folder, see the [repository installation guide](https://github.com/Ch3ck4r/ai-agent-skills#installation).

## References

[Workflow](SKILL.md) · [Tracked-change helper](scripts/redline.py)

## License

[MIT license](LICENSE).
