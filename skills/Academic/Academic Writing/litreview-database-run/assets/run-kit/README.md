# Portable literature-database run kit

This directory is the machine contract for one database or online-library run.
Copy templates to their target artifacts and copy endpoint_gate_matrix.json byte-for-byte
to the run root. Do not copy schema, validator or test-vector files into run data. All
paths stored in reusable artifacts use forward
slashes and a named path root. A platform-specific absolute path is allowed only in
run_contract.json under artifact_path_map.path_roots and must never be baked into a
template or script.

## Template to target mapping

The machine-readable source of this table is run_kit_manifest.json.

| Template | Logical target | Creation rule |
|---|---|---|
| run_contract.template.json | {run_root}/run_contract.json | Create before the first external action. |
| run_state.template.json | {run_root}/run_state.json | Create at run start and update after every durable batch. |
| run_completion.template.json | {run_root}/run_completion.json | Populate only at closure. |
| initial_parent_snapshot.template.json | {run_root}/initial_parent_snapshot.json | Capture once at run start. |
| merge_base_snapshot.template.json | {run_root}/merge_base_snapshot.json | Capture again immediately before a shared merge. |
| merge_plan.template.json | {run_root}/merge_plan.json | Bind to the current merge-base and all inputs. |
| concept_table.template.csv | {run_root}/concept_table.csv | Create during search design. |
| known_item_audit.template.csv | {run_root}/known_item_audit.csv | Record every candidate/holdout item and variant. |
| field_map.template.csv | {run_root}/field_map.csv | Record the database translation. |
| manifest.template.json | {run_root}/manifest.json | Create from the exported chunks. |
| normalized_records.template.csv | {run_root}/normalized_records.csv | One row per source occurrence. |
| occurrence_crosswalk.template.csv | {run_root}/occurrence_crosswalk.csv | Preserve the source-to-canonical join. |
| dedup_report.template.json | {run_root}/dedup_report.json | Bind to normalized data, snapshot and rule hash. |
| recheck_queue.template.csv | {run_root}/recheck_queue.csv | Keep unresolved identity or material-evidence cases. |
| decision_events.template.jsonl | {run_root}/decision_events.jsonl | Start empty; append one real event per line. |
| rules_and_anchors.template.csv | {run_root}/rules_and_anchors.csv | Record executable rule and anchor checks. |
| selection_snapshot.template.csv | {run_root}/selection_snapshot.csv | Regenerate from the single leading selection surface. |
| fulltext_status.template.csv | {run_root}/fulltext_status.csv | One row for every requested work, including failures. |
| reference_manager_import_plan.template.json | {run_root}/reference_manager_import_plan.json | Produce before any manager write. |
| reference_manager_import_mapping.template.csv | {run_root}/reference_manager_import_mapping.csv | Fill before write, then update from read-back. |
| post_import_audit.template.json | {run_root}/post_import_audit.json | Produce only from post-write read-back. |
| post_merge_audit.template.json | {run_root}/audits/post_merge_audit.json | Produce only from target read-back. |
| searchable_index_audit.template.json | {run_root}/audits/searchable_index_audit.json | Preserve before/update/after observations. |
| alle_treffer.template.csv | {funnel_run_root}/Alle_Treffer.csv | Formal funnel table, one row per canonical work. |
| screening_records.template.json | {funnel_run_root}/screening_records.json | JSON representation of the same formal records. |
| fulltext_index.template.csv | {fulltext_root}/00_Volltext_Index.csv | Initialize only if absent; otherwise schema-map and merge. Never overwrite an existing central index. |

## Encoding and value rules

- Generated CSV is UTF-8 without a byte-order mark, semicolon-delimited and written
  with an explicit header. LF is the canonical generated line ending; an imported raw
  export keeps its original bytes and line endings.
- A CSV unknown scalar is an empty cell. The literal strings null, None, N/A and
  unknown are data values only when an artifact schema explicitly permits them.
- A CSV list-valued cell is compact JSON array text: [] for an empty list and, for
  example, ["WoS","Scopus"] for two values. Sort set-like lists by Unicode code point
  after NFC normalization; preserve order only where the schema says order is meaningful.
- JSON unknown scalars use null. Empty lists use []; an empty string is a real string
  and must not stand in for null. Omit neither required keys nor required empty lists.
- Every timestamp uses ISO 8601 with an explicit UTC offset, for example
  2026-09-08T09:30:00+02:00 or 2026-09-08T07:30:00Z. A calendar date alone is not a
  timestamp.
- SHA-256 values are 64 lowercase hexadecimal characters and always hash the exact bytes
  named by the adjacent path. Recompute a hash after any byte change.
- source_record_id identifies one database occurrence inside the run.
  canonical_work_id identifies the cross-database work. Never substitute one for the
  other. occurrence_crosswalk.csv is the authoritative join.
- status_axis names the independent state machine being changed: funnel,
  core_selection, fulltext, reference_manager, searchable_index, literature_role or
  coding. canonical_status, adjudicated_status and effective_status are state bases
  inside an axis. For funnel files status_axis is always funnel and formal_count_basis
  states whether canonical_status or effective_status supplies the reported counts.
- Canonical storage_state values are cache_only, reference_manager_only and both.
  Legacy local maps to cache_only and legacy reference_manager maps to
  reference_manager_only during an explicit migration; do not mix vocabularies in one
  artifact.

CSV headers, list fields, enums and nullability are fixed in
csv_artifacts.schema.json. Alle_Treffer.csv has the dedicated
alle_treffer.csv.schema.json. screening_records.json is governed by
screening_records.schema.json. JSONL and nested record shapes are in
run_records.schema.json.

## Query variants and input bindings

run_contract.json stores every candidate, holdout and final query in
search.variants[]. A filled variant records its role, protocol and executed query paths
and hashes, filters, access scope, execution time, timezone, displayed count, known-item
evidence and whether it was selected for export. Exactly one successfully executed
variant may have selected_for_export=true for an export manifest. manifest.json repeats
that variant ID and both query hashes so an export cannot silently drift from the
executed search.

The contract names path roots and maps every logical artifact to a root plus a portable
relative path. Each transformation records the path and SHA-256 of every material input:
the selected query and chunks for normalization, normalized data and dedup rule for
deduplication, both parent snapshots for merging, the leading selection file and
semantic projection for import, and manager snapshots for read-back audits.

## Snapshot and write rules

initial_parent_snapshot.json records inherited state before external action.
merge_base_snapshot.json is a distinct, fresh observation immediately before a shared
write. A merge plan is invalid if its merge-base path/hash, semantic sets or target
hashes drift. One writer applies it. post_merge_audit.json then reconciles planned and
actual creates, updates, provenance-only changes, count equations, ID/dedup collisions
and protected cells.

The full-text status ledger covers every requested work. The central full-text index
contains validated PDF holdings only. `cache_file_path` is relative to the declared
`fulltext` root; `reference_manager_backing_file_path` is relative to the declared
`reference_manager_files` root. Both are portable forward-slash paths. A passing row
binds `representation_evidence_path` inside the run to its exact SHA-256. That JSON names
the parser and version and records observed bytes, pages, digest and `%PDF-` result for
every present PDF location. A complete official publisher HTML representation may pass
readable_fulltext only with provider, URL, version, access time, identity and content-
completeness evidence; it never passes validated_pdf_acquisition or enters the PDF index.
A reference-manager-only or `both` holding needs an existing, resolvable backing file,
stored digest and passing parser/page evidence.

A readable-full-text or validated-PDF gate passes only when every canonical work listed
in target_scope.fulltext is covered. A ledger blocker or missing target makes the
corresponding gate blocked; partial success cannot be promoted to pass.
`target_scope.fulltext.required_representation` is always either `readable_fulltext` or
`validated_pdf`. `readable_fulltext` permits a validated PDF or complete publisher HTML;
`validated_pdf` permits only a validated PDF. The `validated_pdf_acquisition` and
`end_to_end` endpoints require `validated_pdf`. The `final_core` and `readable_fulltext`
endpoints apply the declared value and cannot pass a representation that is weaker than
that contract value.
For `final_core` and `end_to_end`, `scope_relation_to_final_core=exact` requires the
full-text target IDs to equal all `selection_state=final_core` IDs in the current
selection snapshot. `declared_superset` is permitted only for an intentionally broader
acquisition scope and requires a non-empty `scope_expansion_reason`; every final-core ID
must still be present.

reference_manager_import_plan.json is a dry run bound to both the complete selection-file
hash and selection_semantic_sha256 plus a current reference-manager snapshot. The runtime
semantic hash is recomputed from `selection_snapshot.csv` with the versioned projection in
`selection_semantic_hash.test.json`: CSV lists are decoded, declared integers are typed,
strings are Unicode-NFC normalized, set-like lists and records are sorted as declared,
and canonical compact UTF-8 JSON is hashed. Contract, plan and post-import audit must all
equal that current byte hash, semantic hash and schema version. The
mapping and post-import audit preserve source and canonical IDs, bibliographic matching,
planned action, pre-existing and observed parent keys, expected and observed collections,
attachment/read-back fields and byte/content equivalence. searchable_index_audit.json
records separate before and after status observations; an index count never proves
acquisition, reading or coding.

## Endpoint closure

endpoint_gate_matrix.json is the machine-readable package form of the endpoint-to-gate
mapping. The main SKILL contains the normative single-file fallback, and package
validation checks parity between them. Copy the selected endpoint's required_gates
exactly into run_contract.json. Add
independent_verification only when
audit_policy.require_independent_verification=true. A required gate may never be
not_applicable.

At closure, populate every gate in run_completion.json. endpoint_status is:

1. complete only when every required gate is pass;
2. failed when at least one required gate is fail;
3. blocked when no required gate failed and at least one is blocked or missing.

checker_kind and independent are separate. Before a successful closure,
`capabilities.independent_checker.status` must be `available` or `unavailable` and its
check time, method, evidence path and evidence hash must validate. `available` requires
`adversarial_audit_executed.independent=true`. Same-agent falsification is allowed only
with a proven `unavailable` status; `partial`, `unknown` and `not_applicable` do not justify
it. Same-agent work cannot pass independent_verification.

The other closure fields are derived, not editorial labels. For each endpoint, resolve
its matrix gates plus the conditional independent gate when enabled; that endpoint is
completed exactly when all resolved gates pass. `highest_completed_main_chain_endpoint`
is the last passing endpoint in matrix `main_chain` order, or null. The branch list is
every passing branch endpoint in matrix order. `workflow_maturity` is null when no main-
chain endpoint passes; otherwise it follows this fixed map: `search_pilot=pilot`;
`executed_search`, `normalized_export`, `deduplicated_run=provisional`;
`closed_full_funnel`, `central_merge`, `provisional_core_selection=canonical`; and
`final_core=final`. Branch completion never raises maturity.

## Validation

The validator uses only the Python standard library:

    python validate_run_kit.py --kit .
    python validate_run_kit.py --run PATH_TO_RUN
    python SKILLS/build_skill_packages.py --validate-only

Kit validation checks inventory and template mappings, duplicate JSON keys, JSONL syntax,
exact CSV headers, endpoint/gate closure semantics, schema parity, empty event/record
templates, snapshot separation, matrix hashes and the semantic-hash test vector.
Run validation additionally checks the selected endpoint, exact required-gate list,
completion derivation, ISO timestamps, SHA-256 syntax, JSON-array CSV cells and, when
resolved funnel paths are available, parity between Alle_Treffer.csv and
screening_records.json. A parser success is structural evidence; it does not claim
spreadsheet rendering, database access or scientific correctness.
