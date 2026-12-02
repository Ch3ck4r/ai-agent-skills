Parts of this README were generated with LLM-Agents

# Zotero Document Integration - Citation Manager

Reconcile citations in a Word document with its bibliography and Zotero collection. Inspect citation fields, repair them when requested and verify the refreshed document.

[Academic Writing in the skill catalog](https://github.com/Ch3ck4r/ai-agent-skills#academic-writing)

## What to provide

Supply a saved DOCX, its revision state and the target library or collection.

## What you get

An inventory keyed to occurrences and records. Collection changes and document edits have separate scopes. For Word changes, the report records which native checks ran on the delivered copy.

## Example request

> Compare the citations in this manuscript with the Zotero collection. List ambiguous matches before adding any records.

## Requirements

Field inspection uses Python 3 and `lxml`. A native bibliography refresh requires Word for Windows with the Zotero Word add-in.

## Installation

### Command line

From the target project, run the command for your agent with a GitHub CLI version that includes `gh skill install`. To install across your projects, change `--scope project` to `--scope user`.

**Codex**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Academic/Academic Writing/zotero-document-integration-citation-manager" --pin 2026-12-02-p1 --agent codex --scope project
```

**Claude Code**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Academic/Academic Writing/zotero-document-integration-citation-manager" --pin 2026-12-02-p1 --agent claude-code --scope project
```

### Install by prompt

Paste the prompt for your agent into a local session with access to the project and GitHub.

**Codex**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/zotero-document-integration-citation-manager.zip> and install the complete `zotero-document-integration-citation-manager/` folder under `.agents/skills/` for this project. Ask before replacing an existing copy. Verify that `.agents/skills/zotero-document-integration-citation-manager/SKILL.md` exists and show its path.

**Claude Code**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/zotero-document-integration-citation-manager.zip> and install the complete `zotero-document-integration-citation-manager/` folder under `.claude/skills/` for this project. Ask before replacing an existing copy. Verify that `.claude/skills/zotero-document-integration-citation-manager/SKILL.md` exists and show its path.

### Manual installation

Download [zotero-document-integration-citation-manager.zip](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest/download/zotero-document-integration-citation-manager.zip) from the latest release. Upload it in Claude’s skill manager, or extract the complete `zotero-document-integration-citation-manager/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code.

For CLI installation from an extracted folder, see the [repository installation guide](https://github.com/Ch3ck4r/ai-agent-skills#installation).

## References

[Workflow](SKILL.md) · [Word field checks](references/word-fields.md)

## License

[MIT license](LICENSE).
