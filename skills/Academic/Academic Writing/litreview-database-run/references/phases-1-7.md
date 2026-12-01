# Phases 1–7: from inheritance to the cross-check

Full procedure for phases 1–7 of `litreview-database-run`. The overview table, the
non-negotiables, the artifact contract and the verification gates are in `SKILL.md`;
phases 8 and 9 are in `phases-8-9.md`. Paths are relative to the skill folder.

## Contents

- 1. Inherit before you search
- 2. Build and verify the search string
- 3. Export and fix the record set
- 4. Deduplicate against the existing corpus — before screening
- 5. Screen through the funnel
- 6. Cross-check — independent where possible, explicit about limits
- 7. Split heavy work when the environment supports isolation

### 1. Inherit before you search

Read the project handover, then the codebook, then the central registers. Establish: the
research question, the criteria in force with their version date, the ID namespace already
used, the counts the method chapter currently claims, and which known items are already
covered. Never start a run against a remembered rule set. Identify the human-owned fields
and the exact requested stopping point: search pilot, executed search, screened funnel,
central merge, core selection, full-text acquisition, reference-manager import or all of
them. Probe file write, browser/session, network, spreadsheet, PDF-parser and
reference-manager parent read/write, attachment read/write and searchable-index
read/write capabilities with one cheap operation each and record the result in the run
contract. A capability reported by another platform or earlier session is historical
until checked here.

### 2. Build and verify the search string

Start from the RQ, scope statement and inclusion criteria, not from a previous database's
syntax. Create `concept_table.csv` with one row per construct/block and columns for canonical
concept, synonyms and spelling/hyphen variants, abbreviations, broader/narrower terms,
term source (seed paper, review, thesaurus or pilot record), target field, expected false
positive and keep/drop rationale. Use confirmed relevant seed papers and positioning
reviews to harvest vocabulary, but keep a hold-out subset so the known-item test is not
entirely the material used to tune the string. AND between concepts, OR within a concept;
record every substantive term added or removed.

Then translate the canonical blocks into the database's own syntax — field codes,
wildcards, proximity operators, phrase handling and boolean precedence differ everywhere.
Preserve the **block structure** and critically evaluate the **asymmetric field design**
that the reference run established:

- In the reference protocol, generic governance and risk terms belong in **title and
  author keywords**, while AI-bound compounds can use the **topic/abstract field**.
  Putting the generic terms in the abstract field tripled the result set (13,456 against
  4,505) without a demonstrated matching gain. Treat that allocation as the starting
  hypothesis: reproduce the relevant field comparison and choose from the new database's
  measured unique records rather than assuming the ratio transfers.
- Build a baseline, a broader sensitivity variant, a narrower precision variant and at
  least one block/field ablation where the interface permits. Four variants are a useful
  default, not a reason to fabricate unsupported syntax: if the platform allows fewer,
  record the limitation and the exact tests that remain. Measure comparable variants **on
  one day, in one session, with editions/indices and all UI filters fixed**. Counts drift.
  Compare stable result identifiers and inspect records unique to each variant where the
  interface permits; hit counts alone establish neither recall nor precision.
- Run a **known-item test** and report its true denominator. `6/6` meant six of nine
  candidate DOIs — three were not indexed in that database at all. That gap is itself the
  documented argument for adding further databases, so carry it forward.
- Record which indices/editions the access actually offers. "Not found in this access" is
  never "not indexed".
- Diff the executed string against the stored string **character by character** and
  explain every difference. A document-type filter alone explained a 353-record gap
  (4,984 − 353 = 4,631) — the strings were otherwise identical to position 2,607.
- Distrust type filters. `NOT DT=(Review)` still left **417 reviews** in the export, 130
  of them typed `Article`; the loss in the other direction was not measurable from the
  export. Plan a manual review sweep regardless of the filter, and if a control run is
  skipped, record that as a decision.

Store the executable string as a file, not only in prose. Also store the database adapter
in `field_map.csv`: protocol concept/block, canonical field, database field code, operator
or proximity translation, wildcard behavior, phrase behavior and any unsupported feature.
Record whether each limit was encoded in the query, applied by the interface afterwards,
or applied only during screening. Copy the executed string back from the results page or
API response when possible; the string you intended to run is not execution evidence.

Record the item-level result in `known_item_audit.csv`. Known-item testing has two parts:
direct identifier/title lookup establishes whether an
item is in the accessible database at all; the candidate search then establishes whether
the string retrieves it. Report `retrieved / retrievable`, plus the larger candidate-pool
denominator and every item that was not retrievable. Add a small set of known false
positives or inspect records unique to the broad variant so a smaller hit count is not
mistaken for higher precision without relevance evidence.

### 3. Export and fix the record set

Export full records including abstracts. Hash every export file into a `manifest.json`.
Build `normalized_records.csv` (or a lossless JSON companion with the same fields) with
one entry per source occurrence and a stable internal ID.

Treat raw exports as immutable. For each page or chunk record the displayed total, export
range, raw-export row count, parsed row count, first and last source identifier, byte size
and SHA-256. Keep these quantities separate:

- `displayed_hit_count` — the interface count at the recorded snapshot;
- `raw_export_rows` — rows physically present across immutable export files;
- `parsed_rows` — rows successfully parsed, including repeated occurrences;
- `unique_native_ids` and `duplicate_occurrences` — uniqueness within the declared
  source-ID scope; and
- `invalid_rows` — exported rows the parser could not accept, with their locators.

Require `raw_export_rows = parsed_rows + invalid_rows` and
`parsed_rows = unique_native_ids + duplicate_occurrences`. Reconcile
`displayed_hit_count = raw_export_rows` only where the interface promises a stable,
complete export; otherwise explain the exact cap or mismatch. Use a saved search, fixed
sort and a recorded snapshot time. Prefer cursor/ID-based pagination or mutually
exclusive query partitions; for range exports, test adjacent chunks for overlaps and
gaps. If the result set can drift during pagination, restart from a stable snapshot or
record the export as incomplete. Detect truncated abstracts and character-set damage
before screening. Preserve the source database's accession ID and raw document type
alongside normalized fields. A workbook is a view, not the only copy of the records.

**ID namespace:** each database gets its own prefix. The first run used bare integers, so
every later database assigns one source-occurrence ID `<DB>-<n>` (`SCO-0001`,
`AIS-0001`) to every exported occurrence. Never reuse or renumber a source-ID range.
Keep source occurrences and canonical works distinct. A normalized source record contains
at least `source_record_id`, database, native accession ID, export batch,
`canonical_work_id` or unresolved match, DOI, title, authors, bibliographic dates, venue,
document type, abstract, language, citations with retrieval date, categories and
raw-field provenance. Several source records may point to one canonical work; no source
occurrence is discarded. At the serialized central merge, an exact duplicate receives
the existing `canonical_work_id`; a genuinely new work receives the project's next
permanent canonical ID, or the first source-record ID only where the project has declared
that rule. Record the allocator rule and allocated ID in `merge_plan.json`; never infer a
canonical ID from an unresolved source occurrence.

After identity resolution, reconcile
`unique_native_ids = occurrences_of_existing_works + occurrences_of_new_works + unresolved_identity_cases`,
and separately `new_canonical_works <= occurrences_of_new_works`. Two native IDs of the same
run may resolve to one new canonical work -- preprint, conference and journal versions of
one paper -- so counting canonical works on the right-hand side makes the equation fail on
exactly the cases it exists to catch. Related-version labels describe records inside those
mutually exclusive buckets and are not another addend.

### 4. Deduplicate against the existing corpus — before screening

The step that saves the most work.

Use the project's existing canonicalizer unchanged throughout the review. Prefer this
identity hierarchy: normalized DOI; another stable publication identifier; exact
normalized title plus year/first author; then a manual near-match review. If the project
already uses `doi:<normalized doi>` and otherwise an 80-character normalized `ti:` key,
keep that key for compatibility and store the full normalized title/year/author beside it
for collision review. Never silently change the key algorithm between databases. Match
against the `Dubletten-Schluessel` column of `Literatur_Gesamtregister.xlsx`.

Normalize a DOI deterministically: Unicode-normalize and trim; lowercase; remove a leading
`doi:`, `https://doi.org/`, `http://doi.org/` or `https://dx.doi.org/`; URL-decode once;
remove surrounding whitespace and terminal citation punctuation, while preserving the
DOI's internal punctuation. Store both raw and normalized forms. Normalize titles with
Unicode case-folding, whitespace collapse and punctuation folding, but retain the full
original title for evidence. Version and hash this logic in the run contract.

- **Key already present** → the record is *not* screened again. Append the database name
  to that row's `Datenbank(en)` cell with ` · ` (`WoS · Scopus`). Funnel decision, codes,
  reasoning and core status stay exactly as they are **unless** the new occurrence brings
  material evidence absent from the prior decision: a fuller abstract, correction or
  retraction, different publication version, or metadata that invalidates identity. Such
  cases enter `recheck_queue.csv`; they are never silently re-screened or silently
  inherited. Report overlap and re-check counts — both belong in the method chapter.
- **Key new** → the record enters this run's funnel and later becomes a new row.

Records without a DOI need the stronger title/year/author comparison: list near-misses for
a human decision instead of merging them silently. A preprint, conference paper, extended
version and journal article may be related publications rather than duplicate records.
Record the relationship and apply the codebook's version rule; a shared title fragment or
author list does not authorize merging. Emit `dedup_report.json` with exact duplicates,
probable matches, related versions and unresolved collisions, plus before/after counts.

### 5. Screen through the funnel

Apply the shared codebook unchanged. Stage order and the rules that matter:

When title/abstract evidence cannot resolve a case, invoke Phase 9's acquisition service
early with `purpose=screening_clarification`. Later core/reserve acquisition uses
`purpose=core_acquisition` or `reserve_acquisition`. This keeps one cache and one audit
trail even though full-text retrieval is needed at more than one point in the workflow.

- Title → abstract → formal stages (duplicate, retraction, publication form) → thematic
  fit → full-text clarification of the unresolved.
- Vet procedural rules **before** the exclusion codes they gate — a named-instrument check
  before a "purely technical" exclusion, for instance. Skipping that produced eight rule
  violations among eighteen re-read suspects drawn from thirty-nine candidates; because
  the selection was deliberately suspicious, that ratio is **not** a base rate.
- Anything not decidable from title and abstract is `U`, not an exclusion. **`U` must be
  zero whenever the funnel closes** -- at `closed_full_funnel` and at every main-chain
  endpoint above it, since each of those requires the `screening_funnel` gate. Only an
  endpoint *below* `closed_full_funnel` may retain unresolved cases, each with its blocker
  and next action.
- Every exclusion carries a code **and** a reason. Enforce mechanically: zero excluded rows
  with an empty code or reason.
- Apply the project's declared treatment of reviews, organisational white papers, grey
  literature and short formats. If reviews are excluded from the analysis corpus, retain
  the canonical exclusion at its declared funnel stage and independently set
  `literature_role=POSITIONING` for relevant reviews. This role never changes funnel
  status, never creates a second screening stream and is never added to the denominator;
  it preserves the literature against which the contribution must be positioned.
- Record the stage at which each decision was made — the stage table is the PRISMA flow
  diagram.
- Open access, missing DOI, an unfamiliar journal, low citation count, absent rating or
  index non-coverage is not integrity evidence. Exclude an outlet as unreliable only on
  documented, case-specific evidence such as a retraction, deceptive practice, serious
  editorial-standard failure or quality-related delisting. Keep topical fit,
  design-appropriate quality appraisal and visibility/prestige as separate judgements.

Calibrate before the bulk: draw a fixed-seed random sample and decide it. **The sampling
frame must be the population you will generalise to.** A calibration drawn from a subset
that was later discarded as a criterion yields no usable rate — that happened, and the
result had to be labelled a rough working assumption rather than a corpus projection. If
two coders run in parallel, compute agreement on whatever overlap exists; an accidental
double-coding is the only reliability sample most single-author reviews get.

### 6. Cross-check — independent where possible, explicit about limits

Every run needs a deliberately adversarial second pass for its consequential outputs:
executed search equivalence, screening exclusions and other screening decisions, core
selection, source evidence and shared register/import changes, as applicable to the
declared end point. Check changed results and their affected dependencies; a purely
typographical, formatting or wording-only correction that preserves meaning, evidence,
numbers and decisions needs ordinary read-back, not a new separate audit. This exception
does not waive any protocol-, user- or end-point-required gate or pre-submission audit.
Use a second human or assistant
with independent context when available; otherwise use isolated subagents if the platform
supports them. On a platform with neither, perform a separate falsification pass after
persisting and closing the production batch, label it **same-agent and non-independent**,
and retain independent checking as a limitation rather than pretending it happened. Apply
the independent checker whenever that capability is available; Same-Agent fallback is
valid only when the capability probe records the independent route as `unavailable`, with
check time, method and evidence. `unknown`, `partial` and `not_applicable` do not justify
the fallback. Same-Agent work cannot pass a separately required
`independent_verification` gate. Apply the checks required by the declared end point:
string equivalence once a search was run,
a screening audit once decisions were made, and a register-merge audit only once a shared
merge was attempted. The cross-check that produced this skill found seven
substantive errors in its own draft, including a fabricated figure and a rule
contradiction.

| Check | What the checker gets | What it must return |
|---|---|---|
| String equivalence | stored string, executed string, hit counts | character-level diff, explanation of every delta |
| Screening audit | random sample of exclusions with full abstracts | per-case verdict, false-exclusion rate with CI |
| Rule consistency | codebook + all decisions carrying a given code | cases where the code contradicts the rule text |
| Register merge | before/after row counts, dedup keys | rows created, rows appended-to, key collisions |
| Core adjudication | competing candidate lists | the differing IDs with a reason per case |
| Written artefacts | the document plus the source records | claims that cannot be substantiated, with citation |

How to brief a checker — all six points, every time:

1. **"Find errors, do not confirm."** Say it literally. A checker asked to review will
   agree; a checker asked to falsify will dig.
2. **Choose and name the checking mode.** For blind second coding, give the rules and
   raw records but withhold the first verdict and its rationale until the second verdict
   is recorded. For claim-to-source, artefact, string-equivalence or merge verification,
   give the exact claim or artefact under test, its sources and rules, and the relevant
   before/after state. Do not treat the author's assurance as evidence or prescribe the
   expected verdict. Compare blind verdicts only afterwards.
3. Demand **evidence per finding**: file plus quotation or figure. Ungrounded findings are
   discarded.
4. **Fix the sample size in advance**, and require the checker to state that a stratified
   sample yields no prevalence estimate.
5. Prescribe the **output sections**: what is wrong · what is confirmed · what is missing ·
   internal contradictions · where a stranger would fail.
6. Name the answer language and tell it to skip summaries and praise.

Adjudication: a checker **proposes**, the main agent adjudicates, **the user decides rule
changes**. A cross-check never silently rewrites a decision. When checker and main pass
disagree, put it to the user with both reasonings and the anchor cases — do not average
them. And remember that a checker reading documentation can be **behind reality**: when a
finding contradicts something you verified live, verify once more, then fix the
documentation — the stale document is the real defect.

### 7. Split heavy work when the environment supports isolation

Fan out whenever volume makes a single pass unreliable — for abstract screening that starts
in the low hundreds, for full-text retrieval almost immediately.

- **Shared schema first.** Fields, allowed codes, evidence levels and the "unresolved"
  value are fixed before any batch starts.
- **Calibration batch.** All agents code the same fixed sample; choose its size from task
  difficulty and corpus size (20–30 is a useful abstract-screening default, smaller may be
  appropriate for long full texts). Reconcile before the rest.
- **Batch size and concurrency.** Choose them from document length, context budget,
  service limits and failure cost; values such as five long papers per worker or 25–50
  metadata records are operating defaults, not methodology. Each batch returns a **file**,
  not prose, and is merged through one validator that checks membership, duplicates,
  allowed codes and mandatory reasons.
- **Back up before every merge.** Merges lose work.
- **Optimistic lock.** Every batch records the hash of the input decision store and the
  assigned ID set. Reject or explicitly reconcile a batch if the base changed while it
  ran; never resolve concurrent decisions by union.
- **Central adjudication.** Extraction never decides inclusion by itself.
- Where the search string has separate semantic blocks, have each subagent report which
  block a record matched, so provenance becomes a column instead of a later reconstruction
  — but only where set membership actually proves it.
- Good split axes: reading bands by priority score, exclusion-code families, per-publisher
  full-text retrieval, PDF acquisition. Bad split axis: one rule's application split across
  agents — that manufactures the inconsistency you are trying to avoid.
