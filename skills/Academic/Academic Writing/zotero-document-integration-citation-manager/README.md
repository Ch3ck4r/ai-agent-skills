# Zotero Document Integration - Citation Manager

Reconcile the citations in a Word document with Zotero records. The workflow also covers field repair, bibliography refresh and verification of document links.

## What to provide

Supply a saved DOCX, its revision state and the target library or collection. Python with lxml can inspect fields. Native refresh requires Word for Windows with the Zotero add-in.

## What you get

An inventory keyed to occurrences and records. Collection changes and document edits have separate scopes. For Word changes, the report records which native checks ran on the delivered copy.

## Example request

> Compare the citations in this manuscript with the Zotero collection. List ambiguous matches before adding any records.

## Installation and reference

Download `zotero-document-integration-citation-manager.zip` from the [release downloads](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest). For project-scoped installation, place the complete `zotero-document-integration-citation-manager/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code. In Claude’s skill manager, upload the individual ZIP.

[Workflow](SKILL.md) · [Word field checks](references/word-fields.md) · [MIT license](LICENSE)

Parts of this README were generated with AI assistance.
