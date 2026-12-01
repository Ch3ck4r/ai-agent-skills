---
name: zotero-document-integration-citation-manager
description: >-
  Reconcile citations from a manuscript with its bibliography and Zotero collection,
  or repair Zotero citation fields in Word. Resolve ambiguous works, add verified
  missing references, check native fields and validate citation-to-reference links
  in Word or PDF. Use litreview-database-run for importing selected review papers,
  screening database results and fetching full texts without duplicate downloads.
license: MIT
compatibility: "Platform-neutral under the Agent Skills standard, written for Claude Code, claude.ai and Codex. Reading and checking need Python 3 with lxml; the native refresh needs Windows with Word and the Zotero Word add-in."
metadata:
  version: "1.2.2"
  updated: "2026-12-01"
---

# Zotero Document Integration - Citation Manager

*Version 1.2.2 · 2026-12-01 (based on 1.2.1).*

Carry out the part that was actually commissioned: **collection**, **Word fields** or both. A commission for a collection includes no Word change; a Word commission does not automatically include corrections to existing Zotero metadata. Commissions and answers already given remain valid; do not ask again about a scope that has been settled.

Base each decision on the current manuscript, library and task. A worked example illustrates how to record ambiguous editions and bibliography-only entries.

## Two operating modes

| Mode | Needs | Covers | Does not cover |
|---|---|---|---|
| **Portable** | Python 3 with lxml, read access to the DOCX, Zotero tools for the collection (for example a Zotero MCP or the local API for reading) | inventory and cross-check (`scripts/zotero_fields.py`), collection work, a prepared DOCX with fields in OOXML, diagnosis of damaged fields | any statement that the fields work in Word or that the bibliography updates |
| **Native** | Windows with Word and the Zotero Word add-in | native refresh of an isolated copy with an observable probe (`scripts/zotero_refresh.ps1`), Add/Edit Citation tests, native readback of the delivered version | – |

Determine at the start which mode is available (step 5 below). Without the native mode, deliver the prepared version marked as not natively checked and name the open native test; never claim "works with Zotero".

## Getting started and choosing the path

1. Read the current project handover and the project entry point, where they exist. If the project names further skills or rule files, they apply in addition. Where they are installed, the direct companions are `source-claim-check` for source checks, `word-redline` for tracked changes in Word and `project-handover` for the handover; a thesis project may route all three through `academic-literature-review-support`. Without them, the protection and check steps of this skill are enough. Do not take over old project paths or earlier approvals as a new authorization.
2. Take the run parameters from the project file or the handover, otherwise ask once: leading DOCX, Zotero library (user or group), target collection, citation style and language, revision view. For Word changes also the author name and the delivery target as in word-redline (proposal: the signed-in user and a copy). Paths, collection names and project tools (such as a jump-link script) belong in the project file, not here.
3. Identify the leading saved DOCX and the commissioned scope. Secure a baseline, SHA-256 and extraction. Check whether Word still holds unsaved changes before a file is to be replaced. A pure inventory may continue on a snapshot that is explicitly marked as saved.
4. Keep four units apart: **citation label** (author/year), **work/publication version**, **Zotero record** (library + key/URI) and **text occurrence/citation field**. None of them can reliably be replaced by the count of another.
5. Check the access that is currently available: reading the DOCX, reading/writing Zotero, Word with the Zotero add-in, native readback and display. This decides the operating mode. Missing functions only limit the phase that depends on them. An import or API success proves no Word function.

| Commission | Instruction to read | Result |
|---|---|---|
| Collect or reconcile sources from the manuscript | [Collection](references/collection-workflow.md) | Source inventory, work mapping, checked additive collection |
| Convert written citations in Word | [Word fields](references/word-fields.md) and the identity section of the collection instruction | Tracked native fields, bibliography, function and preservation check |
| Repair damaged fields or the bibliography; deliver jump links | [Repair and links](references/repair-and-links.md) in addition to Word fields | Diagnosis, native refresh check of the final version, separate Word/PDF link check |
| Review a fictional example | [Worked citation check](references/project-evidence.md) | Evidence for choosing between editions and recording separate checks |

## Shared decision rules

- Include existing fields **and** written citations. Check tables, footnotes and endnotes, the bibliography, appendices and any other text parts that actually exist; record the scope. Report main text, bibliography-only and appendix-only separately. If the edge of the scope is unclear, finish the part that is surely commissioned and keep the disputed subset visible.
- Choose and document the revision view. Deleted text is no current citation; pending insertions are provisional. Existing changes and comments are kept. Assuming an analysis view is not accepting Word revisions.
- Map at the level of works: title, DOI/identifier, year/version, authors, existing source URI and the actual context. Similar names and year letters alone are not enough. Do not merge or delete library duplicates without a commission.
- Keep **identity confirmed**, **support for the statement confirmed** and **acceptance by the user** apart. If the bibliographic identity is clear but the statement is wrongly attributed, the question about the text stays open. If even the identity of the work is unclear, make no automatic mapping; continue with the other unambiguous places.
- Preserve pages/locators, open source/page markers and the wording of the statement. A formatting task justifies no linguistic or technical rewriting.
- **Keep the fields when rewriting.** If text around citations is reworded or shortened, the Zotero fields stay untouched: change only runs outside the fields (word-redline protects fields and refuses to touch them), never retype citations as text and never edit field results by hand. Manual edits set `dontUpdate` or differ from the stored `plainCitation`; the next refresh then asks or overwrites them. If a citation has to be moved, added or extended by a page, that is a field change under [Word fields](references/word-fields.md).
- Plan concretely before every writing step: affected records, memberships, fields or text spans, plus before/after. Check whether the existing user commission covers exactly this change. Clarify only changes that go beyond it.

## Checking and finishing

For large inventories, compare two independent reading paths; a word or regex search alone is no complete survey. Let a separate checker look for errors: give them the original places and the mapping, or the baseline, plan and result; do not prescribe the expected acquittal. Fix the scope of the check beforehand and tie the findings to file and place. If there is no second instance, call the self-check what it is.

**Cross-check of text, bibliography and collection.** At the end of every Word or collection job, run `python3 scripts/zotero_fields.py MANUSCRIPT.docx --collection COLLECTION.json --out check.json` (COLLECTION.json holds the entries of the target collection with `key` and `title`, read for example through the Zotero MCP). Each finding is resolved or reported as open with a reason: cited works without the collection, damaged field codes (also text after the JSON), citations edited by hand, the same author-year label for different works (a/b cases or library duplicates), bibliography entries compared with cited works and `uncited`, author-year citations as plain text outside fields. The numbers are findings, not targets.

Depending on the commissioned end point, show:

- **Collection:** complete target/actual key sets including differences; existing metadata and other memberships preserved; new data actually stored in the intended Zotero fields; Word unchanged if only the collection was commissioned.
- **Word:** unambiguous coverage of every planned place; no duplicate or nested fields; correct identities, locators and citation forms; other content preserved; native resolution by the add-in and a readback afterwards. The revision-carrying final version that is actually delivered must itself go through a native Zotero refresh and be checked afterwards; an isolated acceptance copy followed by a field merge is not enough. An identical check copy protects the main file but must keep all pending user revisions. Valid JSON alone confirms neither the right source mapping nor that the fields update. For the refresh of an isolated copy, use `scripts/zotero_refresh.ps1` with a probe work, then run `zotero_fields.py` again.
- **Navigation:** show the Zotero function, jump links in Word and jump links in the exported PDF separately. The extra navigation layer must be regenerated and checked after every Zotero refresh; a refresh alone does not repair these links. Do not claim a permanent Zotero integration. In the actual PDF, check the link annotations and the target pages/positions. A successful PDF export is no proof of clickable citations.
- **Taking over:** right before replacing, compare the current source hash; if the file changed in the meantime or is locked, stay in the separate package. Apply only if a change to the main file was commissioned, and check the saved target file again. Do not overwrite the original backup.

Deliver short instructions, unambiguous file paths, the check result and open questions. Name separately: collection updated, Word prepared/applied, add-in checked, changes accepted by the user, search index updated and project map updated. None of these statements implies the others. Update affected project handovers and navigation by their rules; a failed index run does not disprove a collection that was read back separately, and it is not reported as a successful refresh either.

## Tools

The portable inspector in `scripts/zotero_fields.py` requires Python 3 and lxml. On Windows, `scripts/zotero_refresh.ps1` accepts the copy folder, probe title and Zotero add-in path. Inspect the saved copy and the report after the native refresh.
