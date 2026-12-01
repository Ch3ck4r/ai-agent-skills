# Phases 8–9: core selection, central registers, full texts and import

Full procedure for phases 8 and 9 of `litreview-database-run`. The overview table, the
non-negotiables, the artifact contract and the verification gates are in `SKILL.md`;
phases 1–7 are in `phases-1-7.md`. Paths are relative to the skill folder.

## Contents

- 8. Core selection and the central registers
- 9. Full texts and reference-manager import
- 9.1 Full-text ledger and acquisition
- 9.2 Five gates before an asset counts as a validated holding
- 9.3 Reference-manager parent import
- 9.4 Attachments and searchable index

### 8. Core selection and the central registers

Core selection applies the C rules on top of Part A fit. Snapshot the versioned rules and
their in/out anchors in `rules_and_anchors.csv`. Write them out in full for the
project; the reference set is:

- **C0 Period.** A year boundary applied on the **bibliographic final year** (not the
  earliest online date). One anchor case is bibliographically 2022 while it appeared online
  in 2021; the alternative rule would have dropped the most-cited work in the corpus.
- **C1 Ranking of selection signals.** Subject fit under I5/I6 is the precondition. Within
  comparable candidates and the same sampling cell, descending: contribution to the RQ and
  the cell · basket/top-outlet membership · rating association and rank · disciplinary
  proximity · age-adjusted citations · quartile. No lower signal compensates for missing
  fit. Missing ratings are documented as "not covered", never scored negatively.
- **C2 Rating vintages stay separate.** Two rating generations are separate attributes and
  are never combined into one figure; an empty rating field is a coverage limit of the
  list, not a quality judgement.
- **C3 Duplicate cell occupancy.** Two contributions on the same case: the analytically
  stronger one is drawn; the second only if it occupies its own cell.
- **C4 Field trial for instrument contributions.** A contribution that *builds* a
  governance instrument enters the core only if the instrument was **applied or evaluated
  in a real organisation**. Constructed, merely illustrated or explicitly synthetic cases
  do not qualify. **Exempt:** contributions that conceptually order governance domains —
  they are measured on the independence of the conceptual contribution instead. This
  exemption is the single most-violated rule in review; a cross-check applied C4 to two
  conceptual papers and had to be overruled case by case.

**Sampling grid.** Core selection is theoretical sampling across a declared grid (in the
reference project: mechanism type × lifecycle phase, 3 × 3). Assign every candidate to a
cell **before** fixing k per cell. **Thinly occupied cells are reported as a research gap,
not filled up.** Reserve exists to fill thin cells, in rank order.

Then write the central files. **Append and merge decisions and provenance; do not discard
or recreate the authoritative history for a new database.** Deterministic views may be
regenerated from that unchanged history. New candidates may trigger a documented global
re-ranking proposal when the selection policy or user asks for it; they never silently
displace a student-decided core or reserve assignment.

The contract already holds `initial_parent_snapshot.json`, the state inherited at run
start. Immediately before the shared write, generate `merge_base_snapshot.json` and
`merge_plan.json` with current target paths, hashes, semantic ID/status sets, counts, open
adjudications, canonical-ID allocations, planned creates, planned updates and protected
fields. Re-read the shared targets immediately before writing. If a hash or semantic set
changed, stop the write, diff the new state and rebuild the snapshot and plan. One
designated writer applies a merge; parallel workers only produce isolated inputs.

**Decision-application ledger.** Store the append-only events in
`decision_events.jsonl`, one event per status change, each with its evidence basis and
locator, actor, timestamp and codebook version. Before applying an adjudication, check that
its `from_status` still equals the canonical status. After the build, record `applied_at`,
target artifact/hash and the validated count delta. Case-specific exceptions belong in
decision data, not as hidden ID lists in generic scripts.

For every downstream write, make its status basis explicit. `canonical_status`,
`adjudicated_status`, `decision_state`, `application_state` and `transition_id` stay
separate, and `effective_status` falls back to `canonical_status` unless a valid, unrevoked
user decision with a still-matching `from_status` carries it. Prefer applying and validating
relevant adjudications before core selection or import. Event fields and the five predicates
behind `effective_status`: `references/run-contract.md` section 5.

**Manual-field protection.** Define a write allowlist and protected column list before
opening a workbook. Existing protected cells must compare equal before and after; new rows
are blank only in the declared manual columns. Preserve formulas, links and unrelated
worksheets unless their update is explicitly part of the run.

Keep `selection_snapshot.csv` beside the workbooks with one
row/event per canonical work and states such as `not_assessed`, `candidate`,
`provisional_core`, `reserve`, `not_selected` and `final_core`. The project's declared
Excel workbook may remain the leading human adjudication surface; the snapshot is the
portable merge/input contract and semantic-hash source, regenerated from the leading
workbook after a validated decision pass. Never let two editable sources both claim to
lead.

Declare the mapping from interface labels (`Yes/Maybe/No`, `Ja/Reserve/Nein/leer`, or a
database's own terms) to the canonical selection states in the run contract. Do not assume
that `Yes` means `final_core`: it may only mean a provisional human choice until the
remaining gates pass.

Define two end points. `provisional_core_selection` verifies effective Part A eligibility,
recorded reasons, disjoint core/reserve sets and explicit selection states. `final_core`
additionally requires all relevant adjudications applied, the full-text gate, grid-cell
assignments, thin-cell handling, final k and machine-readable anchor/rule tests. Both core
and reserve must be eligible under the status basis declared for the artifact; a pending
exception must point to its transition ID. The contract defines the content-full-text
scope: every final-core work must pass it, while reserve works need it only when the target
scope includes them or they are promoted. A validated PDF and a complete official
publisher HTML representation may both satisfy readable-fulltext evidence if the protocol
allows; only the former satisfies `validated_pdf_acquisition`.
Set `target_scope.fulltext.required_representation` to `readable_fulltext` when either is
allowed or to `validated_pdf` when PDF is required. The `validated_pdf_acquisition` and
`end_to_end` endpoints always require `validated_pdf`; no weaker representation may pass
the declared contract.
For either acquisition end point, every work named in its declared target scope must pass.
An explicit blocker makes the ledger complete but sets the corresponding gate to
`blocked`, never `pass`.
For `final_core` and `end_to_end`, declare whether the full-text target is exactly the
current final-core set or an intentional superset. A superset needs a reason; neither mode
may omit a final-core work.

`Literatur_Gesamtregister.xlsx` -- **one row per canonical work**, all databases. Every
source occurrence is preserved separately in `occurrence_crosswalk.csv` with canonical work
ID, run ID, database, native ID and export-file locator. Column order:
`references/run-contract.md` section 6.

Leave `Core` **empty** for records that never reached core assessment and `Nein` only where
a core decision was actually taken — the difference between "checked and rejected" and
"never got there" is the methodologically interesting one.

`Core_Literature_Uebersicht.xlsx` — `UEBERSICHT` (state, rule basis, evidence limits),
`CORE`, `RESERVE`, `AENDERUNGEN` (every addition, removal and funnel transition with its
reason). Keep coding columns present. Existing manual/coding values remain protected;
only new rows start with the declared manual fields empty.

The full cross-database register may omit abstracts to control size because they remain in
the immutable per-run data and are joinable by ID. A curated core/reserve workbook may
carry abstracts when they are needed for manual adjudication. State the choice; never
discard the only copy of the abstract.

### 9. Full texts and reference-manager import

#### 9.1 Full-text ledger and acquisition

**Search first, then store.** The canonical full-text ledger lives in one cross-database
folder, `04b_LiteratureFunnel/Volltexte/`, with `00_Volltext_Index.csv` keyed on the
**dedup key** rather than the database-specific ID. A validated holding may be
`cache_only`, `reference_manager_only` or `both`; a reference-manager child without a
verified readable backing file remains only in the status ledger. Keep
`fulltext_status.csv` as a separate complete status ledger for the
requested set; unlike the index, it also contains missing and blocked records. Minimum
status fields: ID(s), dedup key, reference-manager parent key, year, title, venue, DOI,
file state, representation type, cache-relative and reference-manager-backing-file paths,
representation-evidence path and hash, access/OA observation, source/provider, source
URL, attempt date, version, exact blocker and next reproducible action.

Before acquiring anything, check in this order:

1. the canonical index and cache — the same paper from another database carries the same
   dedup key;
2. the reference manager's attachment children **and their backing files**, not just the
   existence of a child record;
3. the run's evidence folder and any user-supplied files.

Only if all three come up empty, try: direct legitimate OA or institutional-repository
binary; authenticated publisher session; library catalogue/link resolver and licensed
provider; labelled author manuscript; then document delivery or interlibrary loan. Batch
OA resolution by DOI when the service supports it, but throttle and cache responses rather
than assuming a fixed batch size works everywhere.

An authenticated landing page, a resolver labelled "full text" or a PDF visible in a
protected browser viewer proves an access observation, not acquisition. The browser's
authenticated session may not transfer to direct HTTP requests or another tool. Record
failures such as `viewer_only`, `html_instead_of_pdf`, `authentication_failed`,
`security_check`, `catalogue_no_fulltext`, `repository_metadata_only` and
`download_blocked`, with DOI/identifier, catalogue or resolver route, provider, date,
expected version and next manual action. Do not solve CAPTCHAs, bypass access controls or
override operating-system/security-software warnings. Keep partial downloads, login or
landing HTML, viewer wrappers and security pages outside the canonical PDF cache. A
complete official publisher HTML full text may be recorded separately as
`publisher_html_fulltext`; it is readable evidence but does not count as an acquired PDF.

**Store each validated acquisition promptly**, then update the index. A full text left in
a temporary folder gets fetched again. Use a stable filename such as
  `<primary-ID>_<bibliographic-year>_<short-title>.pdf`; sanitize it for the target platform
  without changing the ID. The index records: dedup key, all IDs, databases, bibliographic
  year, title, DOI, core status, filename, cache-relative path,
  reference-manager-backing-file path, bytes, pages, SHA-256, source/provider, source URL
  or identifier, acquisition date, version label, validation method/result,
reference-manager parent key, attachment key and attachment state. It lists only validated
full-text holdings; use only `cache_only`, `reference_manager_only` or `both` for
`storage_state`. A reference-manager-only row must still have a verified readable backing
file and its own hash/pages evidence. The index is not the missing-file to-do list.

#### 9.2 Five gates before an asset counts as a validated holding

1. **Binary integrity.** Require `%PDF`; use content type and size only as warning signals.
   Reject HTML, JSON, login pages, viewer wrappers, `.part` files and security pages even
   when the name ends in `.pdf`. A heuristic such as 15 kB may flag suspicious files but
   cannot establish identity.
2. **Parser check.** Open with an available PDF parser, obtain a plausible page count and
   record encryption, malformed-object or extraction errors. Distinguish "opens" from
   "text extractable"; an image-only but valid PDF may need OCR later.
3. **Bibliographic identity.** Match the normalized DOI where present. Otherwise require a
   strong title match plus author or venue/year evidence from metadata and selected pages.
   Record the comparison method and unresolved discrepancies; a matching landing page is
   not proof about a different downloaded file.
4. **Version and provenance.** Record provider, source, acquisition date and version:
   Version of Record, accepted manuscript, submitted manuscript/preprint or unknown.
   Prefer a legitimately available Version of Record; a labelled accepted manuscript is
   usable but must not be reported as the publisher version. Tie quotations and page
   locators to the exact version read.
5. **Duplicate and version control.** Check target ID/dedup key and SHA-256. Remove no
   competing file silently. If contents are byte-identical, keep one canonical copy and
   log the duplicate; if legitimate versions differ, select one by the declared version
   rule and document the choice. A cleanup or rename is a transformation with source path,
   target path, bytes and hash in the audit trail.

#### 9.3 Reference-manager parent import

- Create `reference_manager_import_plan.json` and
  `reference_manager_import_mapping.csv` as a dry-run from the **leading** selection artifact and a current
  reference-manager snapshot. Bind the plan both to the complete source-file hash and to
  `selection_semantic_sha256`. Version the projection: use the field list in
  `selection_semantic_hash.test.json`; decode the declared JSON-array CSV fields, type its
  four integer fields, normalize every string to Unicode NFC, reject duplicates and sort
  each declared set-like list, then sort records by canonical work ID and dedup key.
  Serialize `{schema_version,records}` as UTF-8 JSON with non-ASCII preserved, object keys
  sorted and compact separators `,` and `:`, and hash those exact bytes with SHA-256. The
  input snapshot must already carry the project's normalized DOI and whitespace values.
  Include identity, selection status, target collection,
  canonical/adjudicated/effective funnel status, application state and transition ID. If
  the file hash changes but the semantic hash does not, only the hashed selection
  projection is unchanged; diff other relevant fields before calling the change
  formatting-only. If the semantic hash changes, regenerate the plan. If a prepared plan is resumed later,
  re-read both the leading selection semantic hash and the current reference-manager
  snapshot before any write; on either drift, rebase and revalidate the plan.
- Search existing parents by normalized DOI, then stable native identifier, then exact
  normalized title plus year/author. Ambiguous matches remain unresolved. Reuse an
  existing parent and add collection membership; a second database occurrence does not
  create a second parent.
- **No candidate dump.** Import only the scope explicitly requested — in the reference
  project, core and the declared reserve in separate collections, never the roughly 1,700
  candidates. Preserve existing unrelated memberships and metadata unless their change is
  separately authorized.
- Execute the validated plan, then write `post_import_audit.json` from a read-back of the
  exact expected and actual parent sets.
  Preserve `planned_action`, `preexisting_parent_key`, `write_result`,
  `observed_parent_key_after` and `readback_result` as separate fields. Confirm no record
  rejected under the declared effective status appears, no intended record is missing,
  collection memberships are additive as planned and every row resolves to one parent
  key. Join identity and collection read-back per row and test unintended overlap between
  core and reserve collections. Keep the pre-write plan, post-write audit and counts of
  reused versus created parents; a planned create must be absent before and present after,
  while a planned reuse must exist before.
- If write access is absent, still deliver the import payload and mapping table
  (database ID · dedup key · parent key if known · target collection) without claiming the
  import happened.

#### 9.4 Attachments and searchable index

Pre-audit every target parent's children. Attach only a file that passed all five gates,
and attach it to the intended regular parent rather than creating another bibliographic
item. Use an idempotent file/hash-aware operation where available and serialize writes to
the shared library. After each batch, read back the children and record parent key,
attachment key, content type, stored/linked state and backing-file existence. Re-hash and
parse the backing file that the reference manager actually stored. Record
`byte_equivalent`, `content_equivalent`, `equivalence_method` and `equivalence_result`.
If hashes differ, compare page counts, repeat DOI/title identity on the stored asset and
compare text fingerprints from several distributed pages, including the first and last;
a plausible but partial or transformed copy must not pass. A PDF child
whose file is missing is an **orphaned attachment record**, not a full text; leave it
untouched unless cleanup is explicitly authorized. Never attach an open candidate, HTML
payload or unvalidated file merely to complete a count.

Finally refresh any local/semantic search index **incrementally** and read its status
before and after. A full-text indexing option extracts text from attachments already
available; it does not acquire missing PDFs and does not prove that every attachment was
successfully extracted. Reserve a forced rebuild for a model/schema change or damaged
index. Batch counters and a separately queried library/index total are different
observations: preserve any unexplained difference instead of reconciling it by arithmetic.
Keep the searchable-index timestamp, document count, error count and update mode in the
audit, while retaining acquisition, attachment, reading and coding as separate states.

**Conditional Zotero route.** When Zotero MCP tools are available, pre-audit parents with
the child-list operation, attach the validated local file idempotently, and read the
children again. For the semantic index, read the index-status operation, run the
incremental update without a forced rebuild, then read status again. **Resolve the actual
tool names against the connected server before calling them**: they differ between
Zotero-MCP versions, and names that were current when one run was documented need not exist
in the next. Where only a local CLI is available, use its documented full-text update
route. Use one documented route unless a failed/partial result
requires a second; a second no-op is not another completed import. Do not hard-code local
binary or database paths into the reusable plan.
