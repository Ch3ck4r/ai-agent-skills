---
name: litreview-database-run
description: >-
  Run or resume a literature-database review, including importing already selected
  papers into Zotero and fetching their full texts once through a shared cache.
  Build and verify searches, export, deduplicate against earlier runs, screen records,
  select core papers and merge registers. Use for a new database, a repeated search
  or an audit of its funnel, exclusions, counts or imports. Start from any completed
  stage. Works with Scopus, AIS eLibrary, IEEE Xplore, EBSCO and ACM DL.
license: MIT
metadata:
  revision: "7"
---

# Literature Database Run

*Revision 7 · 01.12.2026 (Basis: Revision 6).*

A multi-database review fails in predictable places: the same file exists twice with
different content, a record gets screened twice under different rules, a decision from
Tuesday is overwritten by a "Maybe" from Monday, a full text is fetched twice, and a count
in the method chapter can no longer be reproduced. This skill encodes the procedure and
the guardrails that prevent those. Its empirical failure cases come from the completed
Web-of-Science run; the portable artifact contract generalizes those lessons and becomes
empirically validated for another database only after a documented run there.

**The unit of work is one independently versioned database run.** Searches and read-only
screening work for several databases may proceed in parallel only in separate run folders
with separate IDs and state files. Writes to shared registers, the full-text cache and the
reference manager are serialized: validate one run, merge it, read it back, then merge the
next. This preserves throughput without letting concurrent runs overwrite shared state.

**When you also need `academic-literature-review-support`.** This skill is complete for the run
itself: a search pilot, an executed search, a funnel, a merge, a core selection, a
full-text acquisition or an import needs only this skill and its run kit. Load
`academic-literature-review-support` as well in two situations, because it owns those rules and this
skill does not repeat them: a source enters the thesis's reference documents (verify it
under that skill's Principle 1 and its `references/citation-hygiene.md`), or the run
belongs to a thesis project with a handover (its continuity rules for session start and
handover). Without that skill, verify such a source against the publisher record before
it enters any document, and use the project's own handover procedure or
`project-handover`; the minimum is under "Handover" below. The thesis side — research
question, review protocol, citation hygiene, tracked-changes editing — always belongs to
`academic-literature-review-support`.

## Start here: one database run

1. **Fix the end point first.** Choose one endpoint ID from
   `assets/run-kit/endpoint_gate_matrix.json` — `search_pilot`, `executed_search`,
   `normalized_export`, `deduplicated_run`, `closed_full_funnel`, `central_merge`,
   `provisional_core_selection`, `final_core`, the side branches `readable_fulltext`,
   `validated_pdf_acquisition`, `reference_manager_import` and `searchable_index_update`,
   or `end_to_end` — and stop there. A run that goes further than asked spends the
   expensive steps nobody requested.
2. **Read the project before the database:** handover, codebook, central registers
   (Phase 1). Never start against a remembered rule set.
3. **Create the run folder and its two starting files** from `assets/run-kit/` before the
   first external action: `run_contract.json`, with the endpoint's required gates copied
   exactly from the matrix, and `initial_parent_snapshot.json`. Layout and fields: "Folder
   and file convention" below and `references/run-contract.md`.
4. **Work through only the phases the end point needs** (table under "The nine phases").
   Read a phase's section in `references/` before executing it, persist after every batch
   and update `run_state.json` as you go.
5. **Close with the gates.** Fill `run_completion.json` for every required gate, run
   `python assets/run-kit/validate_run_kit.py --run <run folder>`, state what was not run,
   and write the handover.

The twelve non-negotiables below apply in every phase.

## Non-negotiables

1. **One leading copy, and say which.** A deliverable has one leading path. Superseded
   versions move to `Archiv/` under a name that states what they are
   (`..._Zwischenstand_167er-Reserve_...`), never the same basename in a second folder.
   Legitimate second copies exist — a project-area mirror of the codebook, a platform
   upload — and they are **copies, not independent main versions**: read the leading one
   first, then align both, and never let a mirror accumulate its own edits. What must
   never exist is two files with the same name and different content: that produced a
   funnel workbook with 167 reserves in one folder and 142 in another, and an import plan
   built from the wrong one. Decide which copy leads **by content**, not by filename or
   timestamp — a file named "final" is a claim, not evidence.
2. **A later decision beats an earlier one; a conditional note is not a rejection.**
   Decision stores are *resolved*, never unioned. "Has a Maybe somewhere" is not a status.
   When a record carries a Maybe from screening and a No from the later full-text
   clarification, it is a No — building a reserve by union once put 25 explicitly rejected
   works back in. But a reasoned **reserve condition** ("include only if the ecosystem
   perspective gets its own cell") is a Maybe on purpose: read the reasoning, do not
   pattern-match the label.
3. **Record the text basis of every decision, and re-check the truncated set.** Screening
   at scale runs on shortened abstracts; that is legitimate if the truncation budget is
   declared (e.g. 300-character head plus method-bearing sentences, 560 characters total,
   against a median full abstract of ~1,337) and if the decisions taken on that basis are
   **systematically re-checked afterwards**. In the reference run, 926 of 937 decisions
   rested on excerpts; on the accidental double-coded overlap, 6 of 17 exclusions flipped
   once the full text was visible, and the systematic re-check found one substantive error
   plus one wrong justification. Never let a *downgrade* stand on a truncated excerpt
   alone.
4. **Citation counts are a function of age, not of quality.** They may rank within
   comparable years; they may never carry an exclusion, alone or combined. Check the
   citation median per year before believing any citation-based cut: falling
   41 · 25 · 22 · 5.5 · 2 · 0 across the window means "few citations" = "published
   recently". Works under 24 months get no negative citation value. In the reference run,
   294 of 438 rejections in the manual **core pre-sort** were citation-based, and a sample
   of the unreviewed ones showed **32.5 % clear false demotions** (95 % CI 18.0-47.0,
   n = 40). Those are Part B *selection* rejections, not funnel exclusions; they are cited
   here because the same citation reflex reaches into Part A, not as evidence about the
   funnel itself.
5. **The A/B lock is one-way.** Part A (inclusion/exclusion, I/E codes) decides the mapping
   corpus. Part B (selection rules, C codes) decides the core. **A Part B rule must never
   be used as a funnel exclusion.** The reverse does *not* hold: Part A still binds in the
   core selection — C1 makes subject fit under I5/I6 an explicit precondition, and no
   lower-ranked signal compensates for its absence. Write both parts into the criteria
   tables themselves; rules that live only in dated appendices get applied inconsistently
   within days. When a Part B rule appears to remove a work that a Part A rule expressly
   exempts, that is a rule conflict — surface it, never resolve it silently.
6. **Every sharpened rule carries anchor cases.** Two IDs, one "in" and one "out", in the
   criterion row itself. This is the documented answer to a reliability check that came
   back at κ ≈ 0.24, where the corpus would have ranged from ~390 to ~670 depending on
   whose threshold applied. A rule without anchors is a rule two coders will apply
   differently.
7. **Declare the evidence level and application state.** Identified, deduplicated,
   screened, selected for core, file located, file acquired, file validated, attached,
   indexed, read in full, full-text eligible and coded are separate state axes. Three
   decision vocabularies may coexist and must not be mixed: `BEHALTEN/UNKLAR/RAUS`
   (working screening), `E/P/I/U` (canonical funnel), `Yes/Maybe/No` (core selection).
   **A core decision never changes a funnel status.** Keep
   `decision_state=proposed|user_decided|superseded|revoked` separate from
   `application_state=not_applied|applied_to_canonical|validated`: an adjudication file
   records a decision but does not apply it. Until a rebuild and read-back validation finish,
   report current canonical counts and expected post-application counts separately. An
   AI second coding is not an independent human double coding; say so every time.
8. **Record what was deliberately not done.** A skipped control run, a sampling error
   reported rather than reworked — these are user decisions with a date, not omissions.
   Written down, they are an evidence limit; unwritten, they read as sloppiness.
9. **Check a capability before promising it.** Reference-manager write access, browser
   session, network egress, PDF access — verify with one cheap call before planning work
   that depends on it. A reference manager in local-only mode accepts no writes; a browser
   extension that is not connected reaches no authenticated session.
10. **Never fetch a full text twice.** Search the cache before acquiring; stage a new
    payload outside the canonical cache, validate it, then commit it promptly. Phase 9
    (`references/phases-8-9.md`) has the procedure — this is the most expensive step of the whole run and the easiest
    to waste.
11. **Protect human-owned fields.** Before any spreadsheet or register update, declare
    which fields the process may write and which are manual. Preserve every existing
    manual value unless the current user instruction names that field for change. For a
    spreadsheet, compare protected cells as canonical tuples of sheet, stable row key,
    column/coordinate, data type, value or formula and hyperlink target; a rewritten XLSX
    container need not remain byte-identical. New
    rows receive blanks in manual fields; machine suggestions go into separate derived
    fields. Snapshot or hash the protected values and validate them after the merge.
12. **A write succeeds only after read-back.** An API success message, saved workbook or
    completed import command is provisional. Re-open the authoritative target and verify
    the intended IDs, counts, relationships and protected fields. For reference-manager
    work, verify parent identity, collection membership, attachment children and the
    backing file separately. Record partial success instead of turning it into `done`.

## Folder and file convention

```
04a_Literature Search/<DB>/              search strings, protocol, codebook deltas
    <DB>_SearchStrategy.md               variants, hit counts, retrieval date
    <DB>_query*.txt                      executable strings, one per variant
    Run_<YYYY-MM-DD>/                    raw exports, decision files, scripts, manifest
        run_contract.json  run_state.json  run_completion.json
        initial_parent_snapshot.json  merge_base_snapshot.json  merge_plan.json
        concept_table.csv  known_item_audit.csv  field_map.csv  manifest.json
        normalized_records.csv  occurrence_crosswalk.csv  dedup_report.json  recheck_queue.csv
        decision_events.jsonl  rules_and_anchors.csv  selection_snapshot.csv  fulltext_status.csv
        reference_manager_import_plan.json  reference_manager_import_mapping.csv
        post_import_audit.json
        raw/  fulltext_evidence/  audits/  Archiv/  README.md
    Archiv/                              superseded codebook and rule states
04b_LiteratureFunnel/<DB>_<YYYY-MM-DD>/  funnel outputs for this run
    Alle_Treffer.csv  screening_records.json  <DB>_Funnelbericht.md
    Archiv/Sicherungen/  README.md
04b_LiteratureFunnel/                    CENTRAL, cross-database, undated
    Literatur_Gesamtregister.xlsx        one row per canonical work, every database
    Core_Literature_Uebersicht.xlsx      CORE / RESERVE / AENDERUNGEN
    Volltexte/                           full-text cache + 00_Volltext_Index.csv
```

The central workbooks and the full-text cache carry **no database name and no date** —
they span databases, so a date in the name is a lie waiting to happen. Everything else
lives in its run folder. The screening codebook is shared across databases and exists once
as the leading file; a run adds database-specific *procedure* notes, never a second copy of
the criteria.

These names define the portable artifact contract. If an existing project uses other
roots or filenames, put an explicit logical-name → resolved-path mapping in the run
contract instead of duplicating the tree. Within machine artifacts, prefer run-relative
forward-slash paths. The supplied CSV templates use UTF-8 and semicolon delimiters; JSON
timestamps use ISO 8601 with an offset. Preserve the raw line endings of immutable exports.

**Formal counts come from `Alle_Treffer.csv` and `screening_records.json`, never from a
workbook.** The workbooks are reading and working views. A sorting workbook once had 630
rows for a 629-record corpus because one historical case was kept for traceability.

Before the first external action, create `run_contract.json` and
`initial_parent_snapshot.json`. Six fields you cannot start without: `run_id`,
database/library, executed query file and hash, codebook path/version/hash, requested end
point, and available capabilities -- with parent, attachment and searchable-index
capabilities recorded **separately**, because one of them being available says nothing
about the others. `run_state.json` records every phase as `not_started`, `in_progress`,
`complete`, `failed`, `blocked` or `not_applicable`, with artifact paths and validation
results. These two small files make a resumed or cross-platform run reconstructable without
chat history. Update them after each durable batch, never from memory at the end. Full
field list: `references/run-contract.md` section 1.

Use one endpoint ID from the versioned `assets/run-kit/endpoint_gate_matrix.json`:
`search_pilot`, `executed_search`, `normalized_export`, `deduplicated_run`,
`closed_full_funnel`, `central_merge`, `provisional_core_selection`, `final_core`,
`readable_fulltext`, `validated_pdf_acquisition`, `reference_manager_import`,
`searchable_index_update` or `end_to_end`. Copy its required gates exactly into the run
contract; the validator must reject an unknown endpoint, an empty requirement set or a
list that differs from the versioned matrix. Only the main chain is ordered:
`search_pilot -> executed_search -> normalized_export -> deduplicated_run ->
closed_full_funnel -> central_merge -> provisional_core_selection -> final_core`; readable
full text, validated PDF acquisition, reference-manager import and searchable-index updates
are side branches and never raise workflow maturity by themselves.

At closure, create `run_completion.json` with one entry per required gate. Keep **two
closure dimensions apart**: `endpoint_status` (`complete` only when every gate required for
the requested end point passes, `failed` for a completed check with a negative result,
`blocked` when a required check could not run) and the maturity fields
(`highest_completed_main_chain_endpoint`, `completed_branch_endpoints[]`,
`workflow_maturity`). That separation is what stops "search complete" from being read as
"core imported". A same-agent falsification may pass the adversarial-audit gate with
`independent=false`, never a separately required independent-verification gate.

**The gate table, the derivation rules and the complete field lists live in
`references/run-contract.md`.** Read it before writing any of those files, and copy the
starting files from `assets/run-kit/` rather than inventing columns. A single-file import
of this SKILL.md carries the non-negotiables, this contract and the gates, but not the
phase procedures in `references/`: import the whole folder. The exact gate lists must be
taken from the packaged matrix before a run can be validated -- do not reconstruct them
from memory.

**Legacy boundary.** A run performed before this contract may be audited and migrated
from its available evidence, but missing gates remain `blocked` with
`blocker_reason=unavailable_evidence`; do not
claim that the historical run already passed controls introduced later. The Web of Science
run supplied the incidents and empirical examples behind this skill, while adapters for
other databases remain hypotheses until their own executed-query, export and read-back
evidence exists.

## The nine phases

The full procedure of each phase lives in a reference file: phases 1–7 in
`references/phases-1-7.md`, phases 8–9 in `references/phases-8-9.md`. **Read a phase's
section before you execute it**; this table is a map, not a substitute. Run only the
phases the declared end point needs, in this order. Phase 7 is a way of working inside the
other phases, not a step of its own.

| Phase | What it settles | Main artifacts | Gates it feeds |
|---|---|---|---|
| 1. Inherit before you search | criteria in force, ID namespace, counts already claimed, known items, human-owned fields, end point, probed capabilities | `run_contract.json`, `initial_parent_snapshot.json`, `run_state.json` | entry condition for every end point |
| 2. Build and verify the search string | concept blocks, database syntax and field design, variants measured in one session, known-item test with its true denominator, executed against stored string | `concept_table.csv`, `<DB>_query*.txt`, `field_map.csv`, `known_item_audit.csv` | `search_design`, `search_execution` |
| 3. Export and fix the record set | immutable raw exports, reconciled counts, a database prefix for source IDs, source occurrences kept apart from canonical works | `manifest.json`, `normalized_records.csv` | `raw_export`, `normalization` |
| 4. Deduplicate against the existing corpus | one canonicalizer for the whole review; a known work only gains provenance, material new evidence goes to the re-check queue | `dedup_report.json`, `recheck_queue.csv` | `deduplication` |
| 5. Screen through the funnel | shared codebook, stage order, code and reason for every exclusion, `U = 0` when the funnel closes, calibration on the right sampling frame | `Alle_Treffer.csv`, `screening_records.json` | `screening_funnel` |
| 6. Cross-check | adversarial second pass with stated independence, the six-point checker brief, rule changes decided by the user | audit files in `audits/` | `adversarial_audit_executed`, `independent_verification` where required |
| 7. Split heavy work | shared schema, calibration batch, one file per batch, optimistic lock, central adjudication | batch files, merge validator report | — |
| 8. Core selection and the central registers | C rules on top of Part A fit with anchors, cells before k, serialized merge with protected manual fields, decision-application ledger | `rules_and_anchors.csv`, `selection_snapshot.csv`, `merge_base_snapshot.json`, `merge_plan.json`, `decision_events.jsonl`, `occurrence_crosswalk.csv`, the central workbooks | `decision_application`, `central_merge`, `post_merge_audit`, `provisional_core`, `final_core` |
| 9. Full texts and reference-manager import | cache searched first, five gates per PDF, dry-run import plan bound to the semantic selection hash, attachments and index as separate writes with read-back | `00_Volltext_Index.csv`, `fulltext_status.csv`, `reference_manager_import_plan.json`, `reference_manager_import_mapping.csv`, `post_import_audit.json` | `readable_fulltext`, `validated_pdf_acquisition`, `reference_manager`, `searchable_index` |

`decision_application` is required from `closed_full_funnel` on, so a run that applies
adjudications to the funnel reads the ledger rules in Phase 8 before it closes.
`unchanged_inputs_and_cleanup` and `documentation` belong to every end point.

## Verification gates

Run every gate that belongs to the end point in `run_contract.json`, and put the result in
`run_completion.json`. Each has caught a real error.

- **Search design:** RQ/scope, concept table, term provenance, hold-out known items,
  database field map and declared variants are complete and version-bound.
- **Search execution:** stored and executed query text/hash, field translation, access and
  index scope, filters, date/timezone and hit count agree; every difference is explained.
- **Raw export:** all chunks exist; bytes, hashes, ranges and parsed counts reconcile with
  the displayed/exported total; native source IDs are unique within their defined scope.
- **Normalization (`normalization`):** required normalized fields exist; source occurrence IDs are unique;
  normalized records and the occurrence crosswalk reconcile to the export manifest.
- **Deduplication (`deduplication`):** every source occurrence maps to one canonical work or an explicit unresolved
  case; exact overlaps, related versions and near-match decisions reconcile; no uncertain
  match was auto-merged.
- **Funnel:** for genuinely new canonical works,
  `E + P + I + U = new_canonical_works`. Exact overlaps are outside that denominator.
  `POSITIONING_from_search` is an optional role subset of `E`, never another addend;
  external positioning seeds are outside the search-run denominator. No excluded record
  lacks code, reason and evidence basis. `U = 0` only when the contract claims a closed
  full funnel; a paused run may retain `U` with blockers and next actions.
- **Decision application:** every applied transition matched its current `from` status;
  expected and actual deltas agree; target hash and application time are recorded; no
  adjudicated-but-unapplied change is hidden behind a `complete` label.
- **Provisional core:** core and reserve are disjoint and both are subsets of the
  effective eligible mapping corpus; reasons and selection states are explicit;
  `not_assessed` is not collapsed into `No`.
- **Final core:** all relevant funnel transitions are canonically applied and validated;
  core and reserve are subsets of canonical `P ∪ I`; period, grid, thin-cell, final-k,
  declared readable-fulltext and machine-readable anchor/rule checks pass.
- **Central merge:** rows before + genuinely new works = rows after; overlaps only add
  provenance; no dedup key collision; source and semantic selection hashes recorded;
  protected manual cells equal their pre-merge snapshot.
- **Post-merge audit:** the authoritative targets were reopened; actual creates, updates,
  provenance additions, canonical IDs, counts and protected cells match the merge plan.
- **Readable full text:** every work in the declared content-full-text scope resolves to a
  validated PDF or, where the protocol permits, complete official publisher HTML with
  identity, representation, version, URL and access date; eligibility/readability is
  recorded without implying PDF acquisition. A missing target sets this gate to `blocked`.
- **Validated PDF acquisition (`validated_pdf_acquisition`):** every PDF-index row resolves to a validated cache file or a verified readable
  reference-manager backing file, passes the five gates, has pages, source, version and
  SHA-256, and maps to the correct dedup key; no `.part`, HTML payload, duplicate ID or
  unexplained duplicate hash remains in the canonical cache. Every missing requested work
  is present in the status ledger with an exact next action; if it belongs to the declared
  PDF target scope, the gate is `blocked`.
- **Reference manager:** the dry run was built from the current semantic selection;
  expected and actual parent/collection sets are equal; no record rejected under the
  declared effective status is present; planned reuse/create actions reconcile against
  before/after snapshots; each attached PDF has a verified child key and backing file,
  stored hash and parser check, while orphans remain explicitly marked. A final completed
  run has no relevant unapplied selection-driving transition.
- **Searchable index:** status was read before and after the incremental update; timestamp,
  document count, mode and errors are recorded without treating indexing as acquisition or
  reading evidence.
- **Unchanged inputs and cleanup:** files outside the authorized write set have matching
  hashes; temporary payloads are removed only after their information is persisted;
  archive moves/renames have a reversible audit trail.
- **Documentation:** numbers and meanings in the handover, run README, reports, registers
  and workbooks agree. A stale README is how the next session inherits a wrong corpus size
  and is the most recurrent defect in the reference project.
- **Adversarial audit executed:** all adversarial checks required by the end point ran and
  their findings were adjudicated; checker kind and independence are explicit.
- **Independent verification:** include this as a required gate only when the review
  protocol or current user instruction requires an independent checker. Same-agent work
  can never pass it.

The contract contains an end-point-to-gate matrix. A required gate may not be
`not_applicable`; every genuinely non-applicable gate carries a reason. Compute the
overall status with the closure semantics above rather than by judgement after the fact.

State plainly what was **not** run: native spreadsheet recalculation, visual rendering
checks, independent human double coding.

## Environment notes

- The required outputs and gates are platform-neutral; tool names and commands are not.
  Use the available browser, database UI/API, spreadsheet engine, PDF parser and reference
  manager, and record the route in the run contract. Never claim an unavailable route ran.
- Keep portable CSV/JSON plus hashes for machine state even when Excel is the human working
  view. Build or recalculate with Excel, LibreOffice, Python, JavaScript or another available
  engine; distinguish structural checks, native recalculation and visual rendering.
- **Persist after every batch.** Long-running browser sessions, REPLs and agent contexts
  fail. Write intermediate state before continuing. On a fragile interactive bridge, write
  and run a bounded script rather than pasting a large multiline block.
- Treat non-ASCII and long paths as data. Discover paths from the filesystem where
  possible, preserve UTF-8, and verify transferred files by hash; do not make Windows,
  POSIX or a particular cloud-drive layout part of the data model.
- Never disable TLS verification or bypass an access/security control. Use a valid trust
  store or another authoritative route; a certificate or security failure is a recorded
  blocker.
- If the workbook is locked, build an audited candidate copy and re-read the live file
  before applying. If the reference manager is read-only, produce the dry-run payload and
  mapping. If no authenticated browser is available, complete OA/repository checks and
  return exact manual routes. If no independent agent exists, label the same-agent audit
  correctly. These are degraded modes, not reasons to invent success.

## Handover

Finish with the project's handover procedure: in a thesis project the one in
`academic-literature-review-support` (`references/continuity.md`, "Finishing substantive work"),
otherwise `project-handover` or the project's own. Whichever applies, the minimum is the
same: re-read the leading handover immediately before writing, record base revision, what
was executed and verified, new user decisions with their status, files created or moved,
the numbers now in force, what is explicitly still pending, and the next concrete entry
point. Merge rather than overwrite — another assistant may have written to it while the run
was going. Then align the run READMEs and the project mirror of the codebook to the same
numbers.
