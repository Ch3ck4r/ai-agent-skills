# Run contract, endpoint matrix and ledger schemas

Machine contract for `litreview-database-run`. The SKILL.md states the *rules*; this file
states the *field lists, enumerations and tables* a validator needs. Read it before writing
`run_contract.json`, `run_completion.json`, `decision_events.jsonl` or the central register
row, and whenever a gate name, endpoint ID or status value has to be exact.

`assets/run-kit/endpoint_gate_matrix.json` carries the same matrix for machine validation.
Where the packaged JSON and this file disagree, **the JSON leads** and the divergence is a
build defect: the package builder compares both and must fail on a mismatch.

---

## 1. `run_contract.json`

Create it, together with `initial_parent_snapshot.json`, **before the first external
action**. Six fields you cannot start without: `run_id`, database/library, executed query
file and its hash, codebook path/version/hash, requested end point, available capabilities.

The full field set:

`run_id` · database/library · interface or API · access and index scope · date, time,
timezone · query files and hashes · applied UI filters · result cap and pagination ·
export format · codebook path/version/hash · ID prefix · dedup-rule version · leading
central-register paths and hashes · manual-field allow/deny lists · requested end point ·
full-text target scope · `target_scope.fulltext.required_representation` ·
reference-manager target scope and target collections · available capabilities · known
limitations.

Record parent read/write, attachment read/write and searchable-index read/write
capabilities **separately** — one of them being available says nothing about the others.

Where an existing project uses other roots or filenames, the contract carries an explicit
logical-name → resolved-path mapping. It never duplicates the folder tree.

`run_state.json` records every phase as `not_started`, `in_progress`, `complete`, `failed`,
`blocked` or `not_applicable`, with artifact paths and validation results. Update both
files after each durable batch, never from memory at the end.

---

## 2. Endpoint IDs

`search_pilot` · `executed_search` · `normalized_export` · `deduplicated_run` ·
`closed_full_funnel` · `central_merge` · `provisional_core_selection` · `final_core` ·
`readable_fulltext` · `validated_pdf_acquisition` · `reference_manager_import` ·
`searchable_index_update` · `end_to_end`

Only the main chain is ordered:

`search_pilot → executed_search → normalized_export → deduplicated_run →
closed_full_funnel → central_merge → provisional_core_selection → final_core`

Readable full text, validated PDF acquisition, reference-manager import and searchable-index
updates are **side branches** and never raise workflow maturity by themselves.

---

## 3. Embedded endpoint matrix, version 1.0

**Embedded endpoint matrix, version 1.0.** Copy the required gates of the chosen endpoint
**exactly** into the run contract. The validator rejects an unknown endpoint, an empty
requirement set, or a list that differs from the versioned matrix. Append
`independent_verification` to any row only when
`audit_policy.require_independent_verification=true`.

This table is generated from `assets/run-kit/endpoint_gate_matrix.json` and is checked
against it at package build time; a divergence is a build defect, not a documentation
detail. The nine main-chain rows are cumulative in chain order; the four branch rows are
not.

| Endpoint | Required gates, in order |
|---|---|
| `search_pilot` | `search_design`, `adversarial_audit_executed`, `unchanged_inputs_and_cleanup`, `documentation` |
| `executed_search` | `search_design`, `search_execution`, `adversarial_audit_executed`, `unchanged_inputs_and_cleanup`, `documentation` |
| `normalized_export` | `search_design`, `search_execution`, `raw_export`, `normalization`, `adversarial_audit_executed`, `unchanged_inputs_and_cleanup`, `documentation` |
| `deduplicated_run` | `search_design`, `search_execution`, `raw_export`, `normalization`, `deduplication`, `adversarial_audit_executed`, `unchanged_inputs_and_cleanup`, `documentation` |
| `closed_full_funnel` | `search_design`, `search_execution`, `raw_export`, `normalization`, `deduplication`, `screening_funnel`, `decision_application`, `adversarial_audit_executed`, `unchanged_inputs_and_cleanup`, `documentation` |
| `central_merge` | `search_design`, `search_execution`, `raw_export`, `normalization`, `deduplication`, `screening_funnel`, `decision_application`, `central_merge`, `post_merge_audit`, `adversarial_audit_executed`, `unchanged_inputs_and_cleanup`, `documentation` |
| `provisional_core_selection` | `search_design`, `search_execution`, `raw_export`, `normalization`, `deduplication`, `screening_funnel`, `decision_application`, `central_merge`, `post_merge_audit`, `provisional_core`, `adversarial_audit_executed`, `unchanged_inputs_and_cleanup`, `documentation` |
| `final_core` | `search_design`, `search_execution`, `raw_export`, `normalization`, `deduplication`, `screening_funnel`, `decision_application`, `central_merge`, `post_merge_audit`, `provisional_core`, `readable_fulltext`, `final_core`, `adversarial_audit_executed`, `unchanged_inputs_and_cleanup`, `documentation` |
| `readable_fulltext` | `readable_fulltext`, `adversarial_audit_executed`, `unchanged_inputs_and_cleanup`, `documentation` |
| `validated_pdf_acquisition` | `validated_pdf_acquisition`, `adversarial_audit_executed`, `unchanged_inputs_and_cleanup`, `documentation` |
| `reference_manager_import` | `decision_application`, `provisional_core`, `reference_manager`, `adversarial_audit_executed`, `unchanged_inputs_and_cleanup`, `documentation` |
| `searchable_index_update` | `searchable_index`, `adversarial_audit_executed`, `unchanged_inputs_and_cleanup`, `documentation` |
| `end_to_end` | `search_design`, `search_execution`, `raw_export`, `normalization`, `deduplication`, `screening_funnel`, `decision_application`, `central_merge`, `post_merge_audit`, `provisional_core`, `readable_fulltext`, `final_core`, `validated_pdf_acquisition`, `reference_manager`, `searchable_index`, `adversarial_audit_executed`, `unchanged_inputs_and_cleanup`, `documentation` |

---

## 4. `run_completion.json`

One entry per required gate: `pass|fail|blocked|not_applicable`, evidence artifact and
hash, check time, `checker_kind=human|assistant`, `independent=true|false`, optional checker
ID, and the blocker or N/A reason.

Two closure dimensions, kept apart:

- `endpoint_status` = `complete|failed|blocked`. `complete` requires every gate needed for
  the requested end point to pass. Use `failed` for a completed check with a negative
  result, `blocked` when a required check could not run. Downstream phases outside scope
  may be `not_applicable`.
- `highest_completed_main_chain_endpoint`, `completed_branch_endpoints[]` and
  `workflow_maturity` = `pilot|provisional|canonical|final`.

Derive all three from the same matrix: the highest main-chain endpoint is the last endpoint
in chain order whose resolved required gates all pass; completed branches are every passing
branch in matrix order. Maturity is `pilot` at `search_pilot`, `provisional` at
`executed_search|normalized_export|deduplicated_run`, `canonical` at
`closed_full_funnel|central_merge|provisional_core_selection`, and `final` only at
`final_core`; it is **null** when no main-chain endpoint passes.

Note the naming collision and do not conflate the two: `complete` in `run_state.json` means
"this phase finished"; `complete` in `endpoint_status` means "all required gates passed".

A same-agent falsification may pass the `adversarial_audit_executed` gate with
`independent=false`. It can never pass a separately required `independent_verification`
gate.

---

## 5. Decision-application ledger — `decision_events.jsonl`

Append-only. Each event records: event ID · `status_axis` · canonical-work ID · source-record
ID (separately) · stage · `from_status` · `to_status` · result · code · reason ·
evidence basis · evidence locator · actor/origin · timestamp · codebook version · batch ID ·
superseded event · application state. After the build, record `applied_at`, target
artifact and hash, and the validated count delta.

Field spelling is `from_status` / `to_status` throughout — in the ledger, in the merge plan
and in prose.

**The five status bases stay separate:** `canonical_status`, `adjudicated_status`,
`decision_state`, `application_state`, `transition_id`.

`effective_status = transition.to_status` **only** when all of the following hold:

1. `decision_state = user_decided`;
2. `transition.from_status` still equals `canonical_status`;
3. `decision_state` is neither `superseded` nor `revoked` (these are values of the same
   single-valued field, so this is a check on the value, not a second flag);
4. `transition_id` is present;
5. codebook version is present.

Otherwise `effective_status = canonical_status`. A valid pending user decision may drive a
*provisional* artifact only with its transition linked and all five predicates checked.

Case-specific exceptions belong in decision data, never as hidden ID lists inside generic
scripts.

---

## 6. Central register row

`Literatur_Gesamtregister.xlsx` — **one row per canonical work**, all databases. Every
source occurrence is preserved separately in `occurrence_crosswalk.csv` (canonical work ID ·
run ID · database · native ID · export-file locator).

Column order:

`ID · Quell-ID · Datenbank(en) · Jahr · Autoren · Titel · Outlet · Dokumenttyp · DOI-Link ·
Kategorien · Zitationen · Funnel (BEHALTEN/RAUS) · Status kanonisch · Status nach Beschluss ·
Entscheidungsstufe · Ausschlusscode · Code(s) vollständig · Kriterienart · Begründung ·
Evidenz · Volltext geprüft · Core (Ja/Reserve/Nein/leer) · Core-Rang · Core-Code(s) ·
Begründung Core · Quelle Core · Ratings · Mechanismustyp · Phase · Volltext-Gate · Notiz ·
Dubletten-Schlüssel`

`Core` stays **empty** where a work never reached core assessment and is `Nein` only where a
core decision was actually taken — that difference is the methodologically interesting one.

`Core_Literature_Uebersicht.xlsx` — sheets `UEBERSICHT` (state, rule basis, evidence
limits), `CORE`, `RESERVE`, `AENDERUNGEN` (every addition, removal and funnel transition
with its reason).

`selection_snapshot.csv` sits beside the workbooks with one row/event per canonical work and
the states `not_assessed`, `candidate`, `provisional_core`, `reserve`, `not_selected`,
`final_core`.

Declare in the run contract how interface labels (`Yes/Maybe/No`, `Ja/Reserve/Nein/leer`, or
a database's own terms) map onto those canonical states. `Yes` does not mean `final_core`
by itself; it may only be a provisional human choice until the remaining gates pass.

---

## 7. Encoding

CSV templates: UTF-8, semicolon delimiter. JSON timestamps: ISO 8601 with an offset.
Preserve the raw line endings of immutable exports. Within machine artifacts, use
run-relative forward-slash paths.

**Write the CSV templates with a byte-order mark.** Several contract fields carry umlauts
(`Dubletten-Schlüssel`, `Begründung`, `Code(s) vollständig`); semicolon-delimited UTF-8
*without* a BOM opens as mojibake in Excel under a German locale, which is exactly the
audience these files have.
