Parts of this README were generated with LLM-Agents

# Source Claim Check

Check whether the cited passage supports a claim. Verify direct quotations, page references and wording that closely follows the source.

[Academic Writing in the skill catalog](https://github.com/Ch3ck4r/ai-agent-skills#academic-writing)

## What to provide

Supply the cited draft, the available source files and the scope of the review. Identify the edition or version when page numbering differs.

## What you get

A list of findings tied to the claim, source passage and location, with corrections and unresolved source gaps. Automated text matches are assessed in context.

## Example request

> Check the claims and page numbers in section 2 against these PDFs. List passages that need a narrower claim.

## Requirements

The source-corpus and wording checks use Python 3 with `pypdf`. Reading a Word draft also requires `lxml`.

## Installation

### Command line

From the target project, run the command for your agent with a GitHub CLI version that includes `gh skill install`. To install across your projects, change `--scope project` to `--scope user`.

**Codex**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Academic/Academic Writing/source-claim-check" --pin 2026-12-02-p1 --agent codex --scope project
```

**Claude Code**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Academic/Academic Writing/source-claim-check" --pin 2026-12-02-p1 --agent claude-code --scope project
```

### Install by prompt

Paste the prompt for your agent into a local session with access to the project and GitHub.

**Codex**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/source-claim-check.zip> and install the complete `source-claim-check/` folder under `.agents/skills/` for this project. Ask before replacing an existing copy. Verify that `.agents/skills/source-claim-check/SKILL.md` exists and show its path.

**Claude Code**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/source-claim-check.zip> and install the complete `source-claim-check/` folder under `.claude/skills/` for this project. Ask before replacing an existing copy. Verify that `.claude/skills/source-claim-check/SKILL.md` exists and show its path.

### Manual installation

Download [source-claim-check.zip](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest/download/source-claim-check.zip) from the latest release. Upload it in Claude’s skill manager, or extract the complete `source-claim-check/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code.

For CLI installation from an extracted folder, see the [repository installation guide](https://github.com/Ch3ck4r/ai-agent-skills#installation).

## References

[Workflow](SKILL.md) · [Word-sequence comparison](scripts/overlap.py)

## License

[MIT license](LICENSE).
