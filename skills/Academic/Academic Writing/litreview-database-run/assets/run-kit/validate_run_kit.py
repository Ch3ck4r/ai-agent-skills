"""Validate the portable literature-database run kit and instantiated runs.

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import unicodedata
from datetime import datetime
from pathlib import Path, PurePosixPath


ENDPOINTS = (
    "search_pilot",
    "executed_search",
    "normalized_export",
    "deduplicated_run",
    "closed_full_funnel",
    "central_merge",
    "provisional_core_selection",
    "final_core",
    "readable_fulltext",
    "validated_pdf_acquisition",
    "reference_manager_import",
    "searchable_index_update",
    "end_to_end",
)
GATES = (
    "search_design",
    "search_execution",
    "raw_export",
    "normalization",
    "deduplication",
    "screening_funnel",
    "decision_application",
    "provisional_core",
    "final_core",
    "central_merge",
    "post_merge_audit",
    "readable_fulltext",
    "validated_pdf_acquisition",
    "reference_manager",
    "searchable_index",
    "unchanged_inputs_and_cleanup",
    "documentation",
    "adversarial_audit_executed",
    "independent_verification",
)
MAIN_CHAIN = ENDPOINTS[:8]
BRANCH_ENDPOINTS = ENDPOINTS[8:12]
COMMON_GATES = {
    "adversarial_audit_executed",
    "unchanged_inputs_and_cleanup",
    "documentation",
}
PHASES = {
    "inherit_and_contract",
    "search_design",
    "search_execution",
    "raw_export",
    "normalization",
    "deduplication",
    "screening_funnel",
    "decision_application",
    "adversarial_check",
    "central_merge",
    "post_merge_audit",
    "provisional_core_selection",
    "final_core",
    "readable_fulltext",
    "validated_pdf_acquisition",
    "reference_manager_import",
    "searchable_index_update",
    "handover_and_map",
}
CAPABILITIES = {
    "file_read",
    "file_write",
    "browser_session",
    "network",
    "spreadsheet_engine",
    "pdf_parser",
    "reference_manager_parent_read",
    "reference_manager_parent_write",
    "reference_manager_attachment_read",
    "reference_manager_attachment_write",
    "searchable_index_read",
    "searchable_index_write",
    "independent_checker",
}
CAPABILITY_STATES = {"available", "unavailable", "partial", "unknown", "not_applicable"}
GATE_STATES = {"pass", "fail", "blocked", "not_applicable"}
PHASE_STATES = {"not_started", "in_progress", "complete", "failed", "blocked", "not_applicable"}
WORKFLOW_MATURITIES = {"pilot", "provisional", "canonical", "final"}
SHA256_RE = __import__("re").compile(r"^[0-9a-f]{64}$")


class ValidationError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise ValidationError(message)


def _no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValidationError("duplicate JSON key: " + key)
        result[key] = value
    return result


def parse_json_text(text, label):
    try:
        return json.loads(text, object_pairs_hook=_no_duplicate_keys)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValidationError(f"invalid JSON in {label}: {exc}") from exc


def load_json(path):
    data = path.read_bytes()
    require(not data.startswith(b"\xef\xbb\xbf"), f"UTF-8 BOM is not allowed: {path.name}")
    return parse_json_text(data.decode("utf-8"), str(path))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_timestamp(value, label):
    if value is None:
        return
    require(isinstance(value, str) and value, f"{label} must be a non-empty ISO 8601 timestamp")
    candidate = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(candidate)
    except ValueError as exc:
        raise ValidationError(f"{label} is not ISO 8601: {value}") from exc
    require(parsed.tzinfo is not None and parsed.utcoffset() is not None,
            f"{label} needs an explicit UTC offset")


def validate_json_timestamps(value, label="json"):
    if isinstance(value, dict):
        for key, child in value.items():
            if key.endswith("_at") and child is not None:
                validate_timestamp(child, f"{label}.{key}")
            validate_json_timestamps(child, f"{label}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            validate_json_timestamps(child, f"{label}[{index}]")


def validate_matrix(matrix):
    gate_ids = [item.get("id") for item in matrix.get("gate_definitions", [])]
    endpoint_ids = [item.get("id") for item in matrix.get("endpoints", [])]
    require(set(gate_ids) == set(GATES) and len(gate_ids) == len(GATES),
            "endpoint matrix gate inventory differs from the fixed gate vocabulary")
    require(tuple(endpoint_ids) == ENDPOINTS, "endpoint matrix endpoint order/inventory differs")
    require(tuple(matrix.get("main_chain", [])) == MAIN_CHAIN, "invalid main_chain")
    require(tuple(matrix.get("branch_endpoints", [])) == BRANCH_ENDPOINTS,
            "invalid branch_endpoints")
    require(matrix.get("join_endpoint") == "end_to_end", "invalid join_endpoint")
    maturity_map = matrix.get("workflow_maturity_by_main_chain_endpoint")
    require(isinstance(maturity_map, dict) and set(maturity_map) == set(MAIN_CHAIN),
            "workflow maturity map must cover the main chain exactly")
    require(all(value in WORKFLOW_MATURITIES for value in maturity_map.values()),
            "workflow maturity map contains an invalid value")
    maturity_rank = {name: index for index, name in enumerate(
        ("pilot", "provisional", "canonical", "final")
    )}
    require(all(maturity_rank[maturity_map[earlier]] <= maturity_rank[maturity_map[later]]
                for earlier, later in zip(MAIN_CHAIN, MAIN_CHAIN[1:])),
            "workflow maturity map is not monotone")
    by_id = {item["id"]: item for item in matrix["endpoints"]}
    for endpoint_id, endpoint in by_id.items():
        required = endpoint.get("required_gates")
        conditional = endpoint.get("conditional_gates")
        require(isinstance(required, list) and required, f"{endpoint_id} has no required gates")
        require(len(required) == len(set(required)), f"{endpoint_id} repeats a gate")
        require(set(required) <= set(GATES), f"{endpoint_id} has an unknown gate")
        require(COMMON_GATES <= set(required), f"{endpoint_id} misses a common closure gate")
        require(conditional == ["independent_verification"],
                f"{endpoint_id} must condition only independent_verification")
        require("independent_verification" not in required,
                f"{endpoint_id} makes independent verification unconditional")
    for earlier, later in zip(MAIN_CHAIN, MAIN_CHAIN[1:]):
        require(set(by_id[earlier]["required_gates"]) <= set(by_id[later]["required_gates"]),
                f"main-chain gates are not cumulative: {earlier} -> {later}")
    require("post_merge_audit" in by_id["central_merge"]["required_gates"],
            "central_merge must require post_merge_audit")
    require("readable_fulltext" in by_id["final_core"]["required_gates"],
            "final_core must require readable_fulltext")
    require("readable_fulltext" not in by_id["validated_pdf_acquisition"]["required_gates"],
            "validated PDF and readable full text are separate claims")
    require("reference_manager" not in by_id["searchable_index_update"]["required_gates"],
            "searchable-index update must remain an independent branch")
    require(set(by_id["end_to_end"]["required_gates"]) == set(GATES) - {"independent_verification"},
            "end_to_end must require every non-conditional gate")
    return by_id


def resolved_required_gates(matrix_index, endpoint_id, independent_required):
    result = list(matrix_index[endpoint_id]["required_gates"])
    if independent_required:
        result.extend(matrix_index[endpoint_id]["conditional_gates"])
    return result


def derive_endpoint_status(required_names, gate_by_name):
    states = []
    for name in required_names:
        require(name in gate_by_name, f"required gate missing from completion: {name}")
        state = gate_by_name[name].get("status")
        require(state != "not_applicable", f"required gate cannot be not_applicable: {name}")
        states.append(state)
    if states and all(state == "pass" for state in states):
        return "complete"
    if "fail" in states:
        return "failed"
    return "blocked"


def csv_schema_for(kit, schema_index, template_name):
    spec = schema_index["artifacts"][template_name]
    if "schema_ref" in spec:
        ref = load_json(kit / spec["schema_ref"])
        return {
            "header": ";".join(ref["header"]),
            "required_non_null_columns": ref.get("required_non_null_columns", []),
            "json_array_columns": ref.get("json_array_columns", []),
            "enum_columns": ref.get("enum_columns", {}),
        }
    return spec


def read_csv(path, spec, allow_rows=True):
    raw = path.read_bytes()
    require(not raw.startswith(b"\xef\xbb\xbf"), f"UTF-8 BOM is not allowed: {path}")
    text = raw.decode("utf-8")
    rows = list(csv.reader(text.splitlines(), delimiter=";", strict=True))
    require(rows, f"missing CSV header: {path}")
    expected = spec["header"].split(";")
    require(rows[0] == expected, f"CSV header mismatch: {path}")
    require(len(expected) == len(set(expected)) and all(expected),
            f"blank or duplicate CSV header: {path}")
    records = []
    for number, row in enumerate(rows[1:], start=2):
        if not row or not any(cell for cell in row):
            continue
        require(allow_rows, f"template contains a data row: {path}:{number}")
        require(len(row) == len(expected), f"CSV width mismatch: {path}:{number}")
        record = dict(zip(expected, row))
        for name in spec.get("required_non_null_columns", []):
            require(record.get(name, "") != "", f"required CSV value missing: {path}:{number}:{name}")
        for name in spec.get("json_array_columns", []):
            if record.get(name, "") == "":
                continue
            parsed = parse_json_text(record[name], f"{path}:{number}:{name}")
            require(isinstance(parsed, list), f"CSV list field is not a JSON array: {path}:{number}:{name}")
        for name in spec.get("boolean_columns", []):
            if record.get(name, ""):
                require(record[name] in {"true", "false"}, f"invalid CSV boolean: {path}:{number}:{name}")
        for name in spec.get("timestamp_columns", []):
            if record.get(name, ""):
                validate_timestamp(record[name], f"{path}:{number}:{name}")
        for name in spec.get("sha256_columns", []):
            if record.get(name, ""):
                require(SHA256_RE.fullmatch(record[name]) is not None,
                        f"invalid SHA-256: {path}:{number}:{name}")
        for name in spec.get("integer_columns", []):
            if record.get(name, ""):
                try:
                    int(record[name])
                except ValueError as exc:
                    raise ValidationError(
                        f"invalid CSV integer: {path}:{number}:{name}"
                    ) from exc
        for name in spec.get("positive_integer_columns", []):
            if record.get(name, ""):
                try:
                    parsed_integer = int(record[name])
                except ValueError as exc:
                    raise ValidationError(
                        f"invalid positive CSV integer: {path}:{number}:{name}"
                    ) from exc
                require(parsed_integer > 0,
                        f"invalid positive CSV integer: {path}:{number}:{name}")
        for name, allowed in spec.get("enum_columns", {}).items():
            if record.get(name, ""):
                require(record[name] in allowed, f"invalid enum: {path}:{number}:{name}")
        records.append(record)
    return expected, records


def semantic_projection_hash(vector):
    fields = vector["projection_fields"]
    set_fields = set(vector["set_like_list_fields"])
    projected = []
    for source in vector["input_records"]:
        require(set(fields) <= set(source), "semantic hash test vector misses a projection field")
        record = {}
        for name in fields:
            value = source[name]
            if isinstance(value, str):
                value = unicodedata.normalize("NFC", value)
            elif isinstance(value, list):
                value = [unicodedata.normalize("NFC", item) if isinstance(item, str) else item
                         for item in value]
                if name in set_fields:
                    require(len(value) == len(set(value)), f"duplicate set-like value in {name}")
                    value = sorted(value)
            record[name] = value
        projected.append(record)
    projected.sort(key=lambda row: (row["canonical_work_id"], row["dedup_key"]))
    payload = {"schema_version": vector["schema_version"], "records": projected}
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def selection_semantic_hash(records, vector):
    runtime_vector = {
        "schema_version": vector["schema_version"],
        "projection_fields": vector["projection_fields"],
        "set_like_list_fields": vector["set_like_list_fields"],
        "input_records": records,
    }
    return semantic_projection_hash(runtime_vector)


def validate_kit(kit):
    kit = Path(kit).resolve()
    require(kit.is_dir(), f"run-kit directory not found: {kit}")
    for path in sorted(kit.glob("*.json")):
        value = load_json(path)
        if not path.name.endswith(".schema.json"):
            validate_json_timestamps(value, path.name)
    for path in sorted(kit.glob("*.jsonl")):
        raw = path.read_bytes()
        require(not raw.startswith(b"\xef\xbb\xbf"), f"UTF-8 BOM is not allowed: {path.name}")
        for number, line in enumerate(raw.decode("utf-8").splitlines(), start=1):
            if line.strip():
                parse_json_text(line, f"{path.name}:{number}")

    manifest = load_json(kit / "run_kit_manifest.json")
    mapped_templates = [item["template"] for item in manifest["templates"]]
    actual_templates = sorted(path.name for path in kit.iterdir()
                              if path.is_file() and ".template." in path.name)
    require(sorted(mapped_templates) == actual_templates,
            "run_kit_manifest template inventory mismatch")
    require(len(mapped_templates) == len(set(mapped_templates)), "duplicate template mapping")
    logical_names = [item["logical_name"] for item in manifest["templates"]]
    require(len(logical_names) == len(set(logical_names)), "duplicate logical artifact name")
    for item in manifest["templates"]:
        require("\\" not in item["target"], f"non-portable mapped path: {item['target']}")
        require(".." not in PurePosixPath(item["target"]).parts,
                f"unsafe mapped path: {item['target']}")
    for support in manifest["support_files"]:
        require((kit / support).is_file(), f"missing support file: {support}")
    require(manifest.get("run_support_copies") == [{
        "source": "endpoint_gate_matrix.json",
        "target": "{run_root}/endpoint_gate_matrix.json",
        "copy_policy": "copy_exact",
    }], "endpoint matrix copy contract is missing")

    csv_index = load_json(kit / "csv_artifacts.schema.json")
    csv_templates = sorted(path.name for path in kit.glob("*.template.csv"))
    require(set(csv_index["artifacts"]) == set(csv_templates), "CSV schema inventory mismatch")
    for name in csv_templates:
        read_csv(kit / name, csv_schema_for(kit, csv_index, name), allow_rows=False)

    funnel_header = load_json(kit / "alle_treffer.csv.schema.json")["header"]
    screening_schema = load_json(kit / "screening_records.schema.json")
    screening_required = screening_schema["items"]["required"]
    require(set(funnel_header) == set(screening_required),
            "Alle_Treffer and screening_records core fields differ")
    require(load_json(kit / "screening_records.template.json") == [],
            "screening_records template must contain no dummy record")
    require((kit / "decision_events.template.jsonl").read_text(encoding="utf-8").strip() == "",
            "decision-events template must contain no dummy event")
    for name, member in (
        ("manifest.template.json", "chunks"),
        ("dedup_report.template.json", "records"),
        ("reference_manager_import_plan.template.json", "records"),
        ("post_import_audit.template.json", "records"),
    ):
        require(load_json(kit / name)[member] == [], f"{name} must start with an empty {member}")
    require(not (kit / "decision_event.template.jsonl").exists(), "legacy singular event template remains")
    require(not (kit / "parent_snapshot.template.json").exists(), "legacy generic snapshot remains")
    require(load_json(kit / "initial_parent_snapshot.template.json")["snapshot_role"]
            == "initial_parent_snapshot", "initial snapshot role mismatch")
    require(load_json(kit / "merge_base_snapshot.template.json")["snapshot_role"]
            == "merge_base_snapshot", "merge-base snapshot role mismatch")

    matrix_path = kit / "endpoint_gate_matrix.json"
    matrix = load_json(matrix_path)
    matrix_index = validate_matrix(matrix)
    matrix_hash = sha256(matrix_path)
    contract = load_json(kit / "run_contract.template.json")
    completion = load_json(kit / "run_completion.template.json")
    require(contract["input_artifacts"]["endpoint_gate_matrix"]["sha256"] == matrix_hash,
            "run-contract matrix hash is stale")
    require(completion["matrix_sha256"] == matrix_hash, "completion matrix hash is stale")
    require(isinstance(contract["search"].get("variants"), list), "search.variants[] is missing")
    require(contract["search"].get("variant_schema")
            == "run_records.schema.json#/$defs/search_variant", "search variant schema is missing")
    identity = contract["identity"]
    require({"source_record_id_prefix", "source_record_id_scope",
             "canonical_work_id_namespace", "canonical_work_id_allocator_rule",
             "dedup_rule_path", "dedup_rule_version", "dedup_rule_sha256"} <= set(identity),
            "source/canonical identity or dedup hash contract is incomplete")
    require(set(contract["capabilities"]) == CAPABILITIES, "capability inventory mismatch")
    for name, value in contract["capabilities"].items():
        require(set(value) == {"status", "checked_at", "method", "evidence_path",
                               "evidence_sha256", "note"},
                f"capability shape mismatch: {name}")
        require(value["status"] in CAPABILITY_STATES, f"invalid capability state: {name}")
    require(contract["artifact_path_map"]["separator"] == "/", "path map is not portable")
    require(contract["audit_policy"]["require_independent_verification"] is False,
            "template independent-audit policy must default to false")

    require(set(load_json(kit / "run_state.template.json")["phases"]) == PHASES,
            "run-state phase inventory mismatch")
    for value in load_json(kit / "run_state.template.json")["phases"].values():
        require(value["status"] in PHASE_STATES, "invalid phase state")
    gate_rows = completion["gates"]
    require(set(row["name"] for row in gate_rows) == set(GATES)
            and len(gate_rows) == len(GATES), "completion gate inventory mismatch")
    require("overall_status" not in completion and "endpoint_status" in completion,
            "completion uses the wrong top-level status")
    require("highest_completed_main_chain_endpoint" in completion
            and "completed_branch_endpoints" in completion
            and "workflow_maturity" in completion, "completion closure dimensions are incomplete")
    gate_fields = {"name", "required", "status", "evidence_path", "evidence_sha256",
                   "checked_at", "checker_kind", "independent", "checker_id",
                   "blocker_or_na_reason"}
    for row in gate_rows:
        require(set(row) == gate_fields, f"completion gate shape mismatch: {row.get('name')}")
        require(row["required"] is False and row["status"] is None,
                "completion template must not claim a gate result")

    record_schema = load_json(kit / "run_records.schema.json")
    defs = record_schema["$defs"]
    require({"search_variant", "export_chunk", "decision_event", "dedup_decision",
             "reference_manager_import_record", "post_import_record"} <= set(defs),
            "nested record schemas are incomplete")
    require(defs.get("required_fulltext_representation", {}).get("enum")
            == ["readable_fulltext", "validated_pdf"],
            "full-text representation enum is missing or reordered")
    require(contract["target_scope"]["fulltext"].get("required_representation")
            == "readable_fulltext", "run-contract template has an invalid full-text default")
    decision_required = set(defs["decision_event"]["required"])
    require({"canonical_work_id", "source_record_id", "status_axis", "decision_state",
             "transition_id", "application_state", "codebook_version"} <= decision_required,
            "decision-event identity/status contract is incomplete")
    selection_header = csv_schema_for(
        kit, csv_index, "selection_snapshot.template.csv")["header"].split(";")
    require({"selection_policy_sha256", "selection_rank", "grid_axis_1", "grid_axis_2",
             "cell_final_k", "overall_final_k", "thin_cell_decision",
             "fulltext_gate_status", "rule_test_ids", "anchor_test_ids"} <= set(selection_header),
            "selection snapshot lacks final-core fields")
    import_header = csv_schema_for(
        kit, csv_index, "reference_manager_import_mapping.template.csv")["header"].split(";")
    require({"source_record_ids", "databases", "bibliographic_match_method",
             "expected_collections", "observed_collections", "attachment_key",
             "stored_file_sha256", "content_equivalent", "parser_result",
             "reference_manager_snapshot_after_sha256"} <= set(import_header),
            "reference-manager mapping/read-back fields are incomplete")
    require({"target_readback", "count_equations", "protected_cell_comparison"}
            <= set(load_json(kit / "post_merge_audit.template.json")),
            "post-merge audit template is incomplete")
    require({"before", "update", "after", "unexplained_differences"}
            <= set(load_json(kit / "searchable_index_audit.template.json")),
            "searchable-index audit template is incomplete")

    vector = load_json(kit / "selection_semantic_hash.test.json")
    require(semantic_projection_hash(vector) == vector["expected_sha256"],
            "selection semantic-hash test vector failed")
    self_test_contract(matrix, matrix_index)
    return {
        "status": "ok",
        "templates": len(mapped_templates),
        "json_files": len(list(kit.glob("*.json"))),
        "csv_templates": len(csv_templates),
        "gates": len(GATES),
        "endpoints": len(ENDPOINTS),
        "negative_self_tests": 4,
    }


def self_test_contract(matrix, matrix_index):
    sample = resolved_required_gates(matrix_index, "search_pilot", False)
    passed = {name: {"status": "pass"} for name in sample}
    require(derive_endpoint_status(sample, passed) == "complete", "closure pass self-test failed")
    failed = dict(passed)
    failed[sample[0]] = {"status": "fail"}
    require(derive_endpoint_status(sample, failed) == "failed", "closure fail self-test failed")
    blocked = dict(passed)
    blocked[sample[0]] = {"status": "blocked"}
    require(derive_endpoint_status(sample, blocked) == "blocked", "closure block self-test failed")
    invalid = dict(passed)
    invalid[sample[0]] = {"status": "not_applicable"}
    expect_validation_failure(
        lambda: derive_endpoint_status(sample, invalid),
        "required-N/A negative self-test",
    )
    expect_validation_failure(
        lambda: parse_json_text('{"duplicate":1,"duplicate":2}', "negative-test"),
        "duplicate-key negative self-test",
    )
    bad_matrix = json.loads(json.dumps(matrix))
    bad_matrix["gate_definitions"].pop()
    expect_validation_failure(
        lambda: validate_matrix(bad_matrix),
        "matrix-inventory negative self-test",
    )
    expect_validation_failure(
        lambda: validate_timestamp("2026-09-08T10:00:00", "negative-test"),
        "timezone negative self-test",
    )


def expect_validation_failure(operation, label):
    try:
        operation()
    except ValidationError:
        return
    raise ValidationError(label + " failed")


def resolve_artifact(run_root, contract, logical_name):
    path_map = contract["artifact_path_map"]
    item = path_map["artifacts"].get(logical_name)
    if not item:
        return None
    root_value = path_map["path_roots"].get(item["root"])
    if root_value is None:
        return None
    root_path = Path(root_value)
    if not root_path.is_absolute():
        root_path = run_root / root_path
    return root_path / Path(*PurePosixPath(item["path"]).parts)


def resolve_run_file(run_root, stored_path, label):
    require(isinstance(stored_path, str) and stored_path, f"{label} path is missing")
    require("\\" not in stored_path, f"{label} must use forward slashes")
    candidate = Path(stored_path)
    if not candidate.is_absolute():
        candidate = run_root / Path(*PurePosixPath(stored_path).parts)
    candidate = candidate.resolve()
    try:
        candidate.relative_to(run_root)
    except ValueError as exc:
        raise ValidationError(f"{label} must resolve inside the run: {stored_path}") from exc
    require(candidate.is_file(), f"{label} file does not exist: {stored_path}")
    return candidate


def validate_run_file_binding(run_root, stored_path, stored_hash, label):
    require(isinstance(stored_hash, str) and SHA256_RE.fullmatch(stored_hash),
            f"{label} SHA-256 is missing or invalid")
    path = resolve_run_file(run_root, stored_path, label)
    require(sha256(path) == stored_hash, f"{label} SHA-256 does not match file bytes")
    return path


def canonical_members(values):
    return {json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            for value in values}


def resolve_root_file(run_root, contract, root_name, stored_path, label):
    require(isinstance(stored_path, str) and stored_path, f"{label} path is missing")
    require("\\" not in stored_path, f"{label} must use forward slashes")
    relative = PurePosixPath(stored_path)
    require(not relative.is_absolute() and ".." not in relative.parts,
            f"{label} must be a safe relative path")
    root_value = contract["artifact_path_map"]["path_roots"].get(root_name)
    require(isinstance(root_value, str) and root_value,
            f"{label} root is not configured: {root_name}")
    base = Path(root_value)
    if not base.is_absolute():
        base = run_root / base
    base = base.resolve()
    candidate = (base / Path(*relative.parts)).resolve()
    try:
        candidate.relative_to(base)
    except ValueError as exc:
        raise ValidationError(f"{label} escapes its declared root") from exc
    require(candidate.is_file(), f"{label} file does not exist: {stored_path}")
    return candidate


def validate_pdf_location(path, stored_path, evidence, expected_hash, expected_bytes,
                          expected_pages, label):
    require(not str(stored_path).lower().endswith(".part"), f"{label} is a partial file")
    actual_bytes = path.stat().st_size
    actual_hash = sha256(path)
    require(path.read_bytes()[:5] == b"%PDF-", f"{label} lacks %PDF- magic")
    require(actual_bytes == int(expected_bytes), f"{label} byte count differs")
    require(actual_hash == expected_hash, f"{label} SHA-256 differs")
    require(isinstance(evidence, dict), f"{label} parser evidence is missing")
    require(evidence.get("path") == stored_path, f"{label} evidence path differs")
    require(evidence.get("bytes") == actual_bytes, f"{label} evidence byte count differs")
    require(evidence.get("sha256") == actual_hash, f"{label} evidence SHA-256 differs")
    require(evidence.get("pdf_magic_result") == "pass", f"{label} magic evidence failed")
    parser = evidence.get("parser")
    require(isinstance(parser, dict)
            and isinstance(parser.get("name"), str) and parser["name"]
            and isinstance(parser.get("version"), str) and parser["version"]
            and parser.get("result") == "pass"
            and isinstance(parser.get("pages"), int) and parser["pages"] > 0
            and parser.get("pages") == int(expected_pages)
            and parser.get("errors") == [], f"{label} parser/page evidence failed")
    return actual_hash


def validate_representation_evidence(run_root, row):
    evidence_path = validate_run_file_binding(
        run_root, row.get("representation_evidence_path"),
        row.get("representation_evidence_sha256"),
        f"representation evidence {row['canonical_work_id']}",
    )
    evidence = load_json(evidence_path)
    required = {
        "schema_version", "canonical_work_id", "representation_type", "checked_at",
        "readable_result", "content_completeness_result", "bibliographic_identity_result",
        "provenance_result", "duplicate_version_result", "access_observation", "provider",
        "source_identifier_or_url", "version", "accessed_at", "locations",
    }
    require(required <= set(evidence), "representation evidence is incomplete")
    validate_timestamp(evidence["checked_at"], "representation evidence checked_at")
    validate_timestamp(evidence["accessed_at"], "representation evidence accessed_at")
    require(evidence["schema_version"] == "1.0"
            and evidence["canonical_work_id"] == row["canonical_work_id"]
            and evidence["representation_type"] == row["representation_type"]
            and evidence["readable_result"] == "pass"
            and evidence["content_completeness_result"] == "pass"
            and evidence["bibliographic_identity_result"] == "pass"
            and evidence["provenance_result"] == "pass"
            and evidence["duplicate_version_result"] == "pass",
            f"representation evidence failed: {row['canonical_work_id']}")
    for name in ("provider", "source_identifier_or_url", "version", "accessed_at",
                 "access_observation"):
        require(evidence[name] == row[name],
                f"representation evidence differs from ledger: {row['canonical_work_id']}:{name}")
    require(str(row["source_identifier_or_url"]).startswith(("https://", "http://")),
            f"representation URL is invalid: {row['canonical_work_id']}")
    locations = evidence["locations"]
    require(isinstance(locations, dict)
            and set(locations) == {"cache_file", "reference_manager_backing_file"},
            "representation evidence locations are invalid")
    return evidence


def derive_completion_dimensions(matrix, matrix_index, gate_by_name, independent_required):
    def endpoint_passed(endpoint_id):
        names = resolved_required_gates(matrix_index, endpoint_id, independent_required)
        return all(gate_by_name[name]["status"] == "pass" for name in names)

    completed_main = [name for name in matrix["main_chain"] if endpoint_passed(name)]
    highest = completed_main[-1] if completed_main else None
    branches = [name for name in matrix["branch_endpoints"] if endpoint_passed(name)]
    maturity = (matrix["workflow_maturity_by_main_chain_endpoint"][highest]
                if highest is not None else None)
    return highest, branches, maturity


def validate_selection_snapshot(run_root, kit, contract, csv_index, required_gates):
    if not ({"provisional_core", "final_core", "reference_manager"} & set(required_gates)):
        return None
    path = resolve_artifact(run_root, contract, "selection_snapshot")
    require(path is not None and path.is_file(), "selection-dependent gate lacks selection_snapshot.csv")
    spec = csv_schema_for(kit, csv_index, "selection_snapshot.template.csv")
    _, raw_rows = read_csv(path, spec, allow_rows=True)
    records = [csv_record_to_json(row, spec) for row in raw_rows]
    require(records, "selection snapshot is empty")
    ids = [row["canonical_work_id"] for row in records]
    require(len(ids) == len(set(ids)), "selection snapshot repeats a canonical_work_id")
    vector = load_json(kit / "selection_semantic_hash.test.json")
    semantic_hash = selection_semantic_hash(records, vector)
    binding = contract["input_artifacts"].get("selection_snapshot")
    require(isinstance(binding, dict), "contract lacks the selection-snapshot binding")
    bound_path = validate_run_file_binding(
        run_root, binding.get("path"), binding.get("sha256"), "contract selection snapshot"
    )
    require(bound_path == path.resolve(), "contract selection path differs from path map")
    require(binding.get("selection_semantic_schema_version") == vector["schema_version"],
            "contract selection semantic schema version differs")
    require(binding.get("selection_semantic_sha256") == semantic_hash,
            "contract selection semantic SHA-256 is stale")
    return {"path": path.resolve(), "sha256": sha256(path),
            "semantic_sha256": semantic_hash,
            "schema_version": vector["schema_version"], "records": records}


def parsed_jsonl(path):
    events = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if line.strip():
            event = parse_json_text(line, f"{path}:{number}")
            validate_json_timestamps(event, f"{path.name}:{number}")
            events.append(event)
    return events


def csv_record_to_json(record, spec):
    result = {}
    array_fields = set(spec.get("json_array_columns", []))
    integer_fields = set(spec.get("integer_columns", [])) | {"bibliographic_year"}
    for key, value in record.items():
        if key in array_fields:
            result[key] = json.loads(value) if value else []
        elif value == "":
            result[key] = None
        elif key in integer_fields:
            result[key] = int(value)
        else:
            result[key] = value
    return result


def validate_effective_status(records, events):
    superseded = {event.get("supersedes_event_id") for event in events
                  if event.get("supersedes_event_id")}
    by_transition = {event.get("transition_id"): event for event in events
                     if event.get("transition_id")}
    for record in records:
        transition_id = record.get("transition_id")
        application_state = record.get("application_state")
        changed = record["effective_status"] != record["canonical_status"]
        if not transition_id:
            require(not changed, f"effective status lacks transition event: {record['canonical_work_id']}")
            continue
        event = by_transition.get(transition_id)
        require(event is not None, f"transition event is missing: {record['canonical_work_id']}")
        require(event.get("event_id") not in superseded and event.get("revoked_at") is None,
                f"effective status uses superseded/revoked event: {transition_id}")
        require(event.get("canonical_work_id") == record["canonical_work_id"]
                and event.get("status_axis") == "funnel"
                and event.get("decision_state") == "user_decided"
                and record.get("decision_state") == "user_decided"
                and event.get("codebook_version"),
                f"transition is not a valid user_decided event: {transition_id}")
        if changed:
            require(application_state == "pending_application"
                    and event.get("application_state") == "pending_application"
                    and event.get("from_status") == record["canonical_status"]
                    and event.get("to_status") == record["effective_status"],
                    f"effective override is allowed only while pending application: {transition_id}")
        elif application_state == "applied":
            require(event.get("application_state") == "applied"
                    and event.get("to_status") == record["canonical_status"]
                    and record["canonical_status"] == record["effective_status"],
                    f"applied transition must satisfy canonical=effective=to: {transition_id}")
        else:
            require(not changed, f"non-pending transition cannot override status: {transition_id}")


def validate_fulltext_scope(run_root, kit, contract, gate_by_name, required_gates, csv_index,
                            selection_info, endpoint):
    checked_gates = {
        name for name in ("readable_fulltext", "validated_pdf_acquisition")
        if name in required_gates
    }
    if not checked_gates:
        return
    fulltext_scope = contract["target_scope"]["fulltext"]
    required_representation = fulltext_scope.get("required_representation")
    require(required_representation in {"readable_fulltext", "validated_pdf"},
            "invalid target_scope.fulltext.required_representation")
    if endpoint in {"validated_pdf_acquisition", "end_to_end"}:
        require(required_representation == "validated_pdf",
                f"{endpoint} requires target_scope.fulltext.required_representation=validated_pdf")
    targets = fulltext_scope.get("canonical_work_ids")
    require(isinstance(targets, list) and targets and len(targets) == len(set(targets)),
            "required full-text gate needs a non-empty unique target scope")
    if endpoint in {"final_core", "end_to_end"}:
        require(selection_info is not None, "final-core closure lacks a selection snapshot")
        final_ids = {row["canonical_work_id"] for row in selection_info["records"]
                     if row["selection_state"] == "final_core"}
        require(final_ids, "final-core closure has no final_core selection row")
        scope = fulltext_scope
        relation = scope.get("scope_relation_to_final_core")
        if relation == "exact":
            require(set(targets) == final_ids,
                    "full-text target scope must equal the final-core selection")
        elif relation == "declared_superset":
            require(final_ids <= set(targets),
                    "full-text target scope omits a final-core selection")
            require(isinstance(scope.get("scope_expansion_reason"), str)
                    and scope["scope_expansion_reason"].strip(),
                    "declared full-text scope superset lacks its reason")
        else:
            raise ValidationError("invalid final-core full-text scope relation")
    status_path = resolve_artifact(run_root, contract, "fulltext_status")
    require(status_path is not None and status_path.is_file(),
            "required full-text gate lacks fulltext_status.csv")
    status_spec = csv_schema_for(kit, csv_index, "fulltext_status.template.csv")
    _, rows = read_csv(status_path, status_spec, allow_rows=True)
    target_rows = [row for row in rows if row["canonical_work_id"] in targets]
    require(len(target_rows) == len(targets), "fulltext_status does not cover each target exactly once")
    by_id = {row["canonical_work_id"]: row for row in target_rows}
    require(len(by_id) == len(targets), "duplicate full-text target in status ledger")

    field_by_gate = {
        "readable_fulltext": "readable_fulltext_gate",
        "validated_pdf_acquisition": "validated_pdf_gate",
    }
    for gate_name in checked_gates:
        field = field_by_gate[gate_name]
        states = [by_id[target][field] for target in targets]
        require(all(state in {"pass", "fail", "blocked"} for state in states),
                f"{gate_name} ledger state is incomplete")
        for target in targets:
            row = by_id[target]
            if row[field] == "blocked":
                require(row["exact_blocker"] and row["next_action"],
                        f"blocked full-text target lacks blocker/next action: {target}")
        expected = ("blocked" if "blocked" in states else
                    "fail" if "fail" in states else "pass")
        require(gate_by_name[gate_name]["status"] == expected,
                f"{gate_name} gate does not reflect complete target-scope coverage")

    representation_evidence = {}
    pdf_targets = []
    for target in targets:
        row = by_id[target]
        if row["readable_fulltext_gate"] != "pass":
            continue
        require(row["representation_type"] in {"validated_pdf", "publisher_html_fulltext"},
                f"readable target lacks an allowed representation: {target}")
        if required_representation == "validated_pdf":
            require(row["representation_type"] == "validated_pdf",
                    f"target representation is weaker than the contract: {target}")
        require(row["holding_validated"] == "true" and not row["exact_blocker"],
                f"readable target is not a validated holding: {target}")
        for name in ("access_observation", "provider", "source_identifier_or_url",
                     "accessed_at", "version"):
            require(row[name], f"readable target lacks {name}: {target}")
        require(row["content_completeness_result"] == "pass"
                and row["parser_result"] == "pass"
                and row["bibliographic_identity_result"] == "pass"
                and row["provenance_result"] == "pass"
                and row["duplicate_version_result"] == "pass",
                f"readable target has incomplete validation evidence: {target}")
        evidence = validate_representation_evidence(run_root, row)
        representation_evidence[target] = evidence
        if row["representation_type"] == "publisher_html_fulltext":
            require(row["validated_pdf_gate"] != "pass"
                    and not row["cache_file_path"]
                    and not row["reference_manager_backing_file_path"]
                    and evidence["locations"]["cache_file"] is None
                    and evidence["locations"]["reference_manager_backing_file"] is None,
                    f"publisher HTML is incorrectly represented as a PDF: {target}")
        else:
            require(row["validated_pdf_gate"] == "pass"
                    and row["binary_integrity_result"] == "pass"
                    and row["file_state"] == "present"
                    and row["filename"] and row["storage_state"]
                    and row["bytes"] and row["pages"]
                    and SHA256_RE.fullmatch(row["sha256"] or ""),
                    f"validated-PDF ledger evidence is incomplete: {target}")
            pdf_targets.append(target)

    for target in targets:
        if by_id[target]["validated_pdf_gate"] == "pass":
            require(by_id[target]["readable_fulltext_gate"] == "pass"
                    and by_id[target]["representation_type"] == "validated_pdf",
                    f"PDF pass is not also a readable validated PDF: {target}")
            if target not in pdf_targets:
                pdf_targets.append(target)

    for target in pdf_targets:
        row = by_id[target]
        require(row["representation_type"] == "validated_pdf"
                and row["holding_validated"] == "true",
                f"validated-PDF ledger evidence is incomplete: {target}")
    if pdf_targets:
        index_path = resolve_artifact(run_root, contract, "central_fulltext_index")
        require(index_path is not None and index_path.is_file(),
                "validated PDF target lacks the central full-text index")
        index_spec = csv_schema_for(kit, csv_index, "fulltext_index.template.csv")
        _, index_rows = read_csv(index_path, index_spec, allow_rows=True)
        matching_rows = [row for row in index_rows if row["canonical_work_id"] in pdf_targets]
        indexed = {row["canonical_work_id"]: row for row in matching_rows}
        require(len(matching_rows) == len(pdf_targets) and set(indexed) == set(pdf_targets),
                "PDF index must cover every passing target exactly once")
        require(all(row["holding_validated"] == "true" for row in indexed.values()),
                "PDF index contains an unvalidated target")
        for target in pdf_targets:
            status_row = by_id[target]
            index_row = indexed[target]
            for name in ("dedup_key", "filename", "cache_file_path",
                         "reference_manager_backing_file_path", "storage_state", "bytes",
                         "pages", "sha256", "provider", "source_identifier_or_url", "version"):
                require(status_row[name] == index_row[name],
                        f"PDF status/index field differs: {target}:{name}")
            require(index_row["binary_integrity_result"] == "pass"
                    and index_row["parser_result"] == "pass"
                    and index_row["bibliographic_identity_method"]
                    and index_row["bibliographic_identity_result"] == "pass"
                    and index_row["provenance_result"] == "pass"
                    and index_row["duplicate_version_result"] == "pass"
                    and index_row["first_page_check"] == "pass"
                    and index_row["last_page_check"] == "pass",
                    f"PDF index validation evidence is incomplete: {target}")
            storage = index_row["storage_state"]
            require(storage in {"cache_only", "reference_manager_only", "both"},
                    f"invalid PDF storage state: {target}")
            evidence_locations = representation_evidence[target]["locations"]
            cache_hash = None
            backing_hash = None
            if storage in {"cache_only", "both"}:
                require(index_row["cache_file_path"], f"cache path is missing: {target}")
                cache_path = resolve_root_file(
                    run_root, contract, "fulltext", index_row["cache_file_path"],
                    f"cache PDF {target}",
                )
                cache_hash = validate_pdf_location(
                    cache_path, index_row["cache_file_path"], evidence_locations["cache_file"],
                    index_row["sha256"], index_row["bytes"], index_row["pages"],
                    f"cache PDF {target}",
                )
            else:
                require(not index_row["cache_file_path"]
                        and evidence_locations["cache_file"] is None,
                        f"reference-manager-only PDF unexpectedly has a cache path: {target}")
            if storage in {"reference_manager_only", "both"}:
                require(index_row["reference_manager_backing_file_path"]
                        and index_row["backing_file_exists"] == "true"
                        and index_row["reference_manager_parent_key"]
                        and index_row["attachment_key"]
                        and SHA256_RE.fullmatch(index_row["stored_sha256"] or ""),
                        f"reference-manager backing evidence is incomplete: {target}")
                backing_path = resolve_root_file(
                    run_root, contract, "reference_manager_files",
                    index_row["reference_manager_backing_file_path"],
                    f"reference-manager PDF {target}",
                )
                backing_evidence = evidence_locations["reference_manager_backing_file"]
                require(isinstance(backing_evidence, dict),
                        f"reference-manager parser evidence is missing: {target}")
                backing_hash = validate_pdf_location(
                    backing_path, index_row["reference_manager_backing_file_path"],
                    backing_evidence, index_row["stored_sha256"],
                    backing_evidence.get("bytes"), index_row["pages"],
                    f"reference-manager PDF {target}",
                )
            else:
                require(not index_row["reference_manager_backing_file_path"]
                        and evidence_locations["reference_manager_backing_file"] is None,
                        f"cache-only PDF unexpectedly has a backing path: {target}")
            if storage == "reference_manager_only":
                require(index_row["sha256"] == index_row["stored_sha256"],
                        f"reference-manager-only canonical/stored hashes differ: {target}")
            if storage in {"reference_manager_only", "both"}:
                digest_equal = (cache_hash == backing_hash if storage == "both" else True)
                require(index_row["byte_equivalent"] == str(digest_equal).lower(),
                        f"PDF byte-equivalence flag differs from actual hashes: {target}")
                require(index_row["equivalence_result"] == "pass",
                        f"PDF equivalence result did not pass: {target}")
                if not digest_equal:
                    require(index_row["content_equivalent"] == "true"
                            and index_row["equivalence_method"],
                            f"non-identical backing PDF lacks content-equivalence evidence: {target}")


def require_selection_binding(run_root, binding, selection_info, label):
    require(isinstance(binding, dict), f"{label} selection binding is missing")
    path = validate_run_file_binding(
        run_root, binding.get("path"), binding.get("sha256"), label + " selection"
    )
    require(path == selection_info["path"], f"{label} selection path differs")
    require(binding.get("selection_semantic_schema_version") == selection_info["schema_version"],
            f"{label} selection semantic schema version differs")
    require(binding.get("selection_semantic_sha256") == selection_info["semantic_sha256"],
            f"{label} selection semantic SHA-256 is stale")


def validate_reference_manager_audit(run_root, kit, contract, gate, selection_info):
    require(selection_info is not None, "reference-manager gate lacks current selection evidence")
    targets = contract["target_scope"]["reference_manager"].get("canonical_work_ids")
    require(isinstance(targets, list) and targets and len(targets) == len(set(targets)),
            "reference-manager gate needs a non-empty unique target scope")
    plan_path = resolve_artifact(run_root, contract, "reference_manager_import_plan")
    require(plan_path is not None and plan_path.is_file(),
            "reference-manager gate lacks reference_manager_import_plan.json")
    plan = load_json(plan_path)
    validate_timestamp(plan.get("created_at"), "reference_manager_import_plan.created_at")
    require_selection_binding(
        run_root, plan.get("inputs", {}).get("selection_source"), selection_info,
        "reference-manager plan",
    )
    target_contract = contract["target_scope"]["reference_manager"]
    require(plan.get("requested_selection_states") == target_contract["selection_states"]
            and plan.get("target_collections") == target_contract["target_collections"]
            and plan.get("attachments_requested") is target_contract["attachments_requested"],
            "reference-manager plan scope differs from contract")
    plan_records = plan.get("records")
    require(isinstance(plan_records, list)
            and len(plan_records) == len(targets)
            and {row.get("canonical_work_id") for row in plan_records} == set(targets),
            "reference-manager plan records do not cover target scope")

    path = resolve_artifact(run_root, contract, "post_import_audit")
    require(path is not None and path.is_file(), "reference-manager gate lacks post_import_audit.json")
    audit = load_json(path)
    validate_timestamp(audit.get("audited_at"), "post_import_audit.audited_at")
    records = audit.get("records")
    require(isinstance(records, list), "post-import records are missing")
    require({row.get("canonical_work_id") for row in records} == set(targets)
            and len(records) == len(targets), "post-import records do not cover target scope")
    defs = load_json(kit / "run_records.schema.json")["$defs"]
    required_fields = (set(defs["reference_manager_import_record"]["required"])
                       | set(defs["post_import_record"]["allOf"][1]["required"]))
    require(all(required_fields <= set(row) for row in records),
            "post-import record lacks required plan/read-back fields")
    expected_state = audit.get("result")
    require(expected_state in {"pass", "fail", "blocked"}, "post-import audit result is missing")
    require(gate["status"] == expected_state, "reference-manager gate differs from audit result")
    for name, binding in audit["inputs"].items():
        validate_run_file_binding(run_root, binding.get("path"), binding.get("sha256"),
                                  "post-import input " + name)
    require_selection_binding(
        run_root, audit["inputs"].get("selection_source"), selection_info,
        "post-import audit",
    )
    import_plan_binding = audit["inputs"]["import_plan"]
    require(resolve_run_file(run_root, import_plan_binding["path"], "post-import plan")
            == plan_path.resolve(), "post-import audit points to another import plan")
    if expected_state == "blocked":
        require(audit.get("blockers"), "blocked reference-manager audit lacks blockers")
        return
    if expected_state == "pass":
        require(canonical_members(audit["expected_parent_keys"])
                == canonical_members(audit["actual_parent_keys"]),
                "reference-manager parent Soll/Ist sets differ")
        require(not audit["missing_parent_keys"] and not audit["unexpected_parent_keys"],
                "reference-manager parent read-back has differences")
        require(canonical_members(audit["expected_collection_memberships"])
                == canonical_members(audit["actual_collection_memberships"]),
                "reference-manager collection Soll/Ist sets differ")
        require(not audit["missing_collection_memberships"]
                and not audit["unexpected_collection_memberships"]
                and not audit["unintended_collection_overlap"],
                "reference-manager collection read-back has differences")
        require(audit["counts"]["expected_parents"] == len(targets)
                and audit["counts"]["readback_matches"] == len(targets)
                and audit["counts"]["write_failures"] == 0,
                "reference-manager read-back counts do not reconcile")
        if target_contract["attachments_requested"]:
            require(audit["counts"]["attachment_readback_matches"] == len(targets)
                    and audit["counts"]["orphaned_attachments"] == 0,
                    "reference-manager attachment counts do not reconcile")
        for row in records:
            require(row["write_result"] in {"created", "reused"}
                    and row["observed_parent_key_after"]
                    and row["collection_readback_result"] == "pass"
                    and not row["unexpected_collection_overlap"],
                    f"reference-manager row did not pass read-back: {row['canonical_work_id']}")
            if contract["target_scope"]["reference_manager"]["attachments_requested"]:
                require(row["attachment_key"] and row["backing_file_exists"] is True
                        and SHA256_RE.fullmatch(row["stored_file_sha256"] or "")
                        and row["parser_result"] == "pass"
                        and row["equivalence_result"] == "pass",
                        f"attachment read-back is incomplete: {row['canonical_work_id']}")
                evidence_path = validate_run_file_binding(
                    run_root, row.get("attachment_evidence_path"),
                    row.get("attachment_evidence_sha256"),
                    f"attachment evidence {row['canonical_work_id']}",
                )
                evidence = load_json(evidence_path)
                require(evidence.get("canonical_work_id") == row["canonical_work_id"]
                        and evidence.get("representation_type") == "validated_pdf",
                        f"attachment evidence identity differs: {row['canonical_work_id']}")
                location = evidence.get("locations", {}).get("reference_manager_backing_file")
                require(isinstance(location, dict)
                        and location.get("path") == row.get("reference_manager_backing_file_path"),
                        f"attachment backing evidence is missing: {row['canonical_work_id']}")
                backing_path = resolve_root_file(
                    run_root, contract, "reference_manager_files",
                    row["reference_manager_backing_file_path"],
                    f"attachment backing PDF {row['canonical_work_id']}",
                )
                validate_pdf_location(
                    backing_path, row["reference_manager_backing_file_path"], location,
                    row["stored_file_sha256"], location["bytes"],
                    location["parser"]["pages"],
                    f"attachment backing PDF {row['canonical_work_id']}",
                )


def validate_searchable_index_audit(run_root, contract, gate):
    path = resolve_artifact(run_root, contract, "searchable_index_audit")
    require(path is not None and path.is_file(), "searchable-index gate lacks its audit")
    audit = load_json(path)
    for name in ("audit_started_at", "audit_finished_at"):
        validate_timestamp(audit.get(name), "searchable_index_audit." + name)
    expected_state = audit.get("result")
    require(expected_state in {"pass", "fail", "blocked"}, "searchable-index audit result is missing")
    require(gate["status"] == expected_state, "searchable-index gate differs from audit result")
    if expected_state == "blocked":
        require(audit.get("blockers"), "blocked searchable-index audit lacks blockers")
        return
    for section_name in ("before", "after"):
        section = audit[section_name]
        validate_timestamp(section.get("observed_at"), f"searchable_index.{section_name}.observed_at")
        require(isinstance(section.get("document_count"), int)
                and isinstance(section.get("error_count"), int),
                f"searchable-index {section_name} counts are missing")
        validate_run_file_binding(run_root, section.get("snapshot_path"),
                                  section.get("snapshot_sha256"),
                                  f"searchable-index {section_name} snapshot")
    update = audit["update"]
    validate_timestamp(update.get("started_at"), "searchable_index.update.started_at")
    validate_timestamp(update.get("finished_at"), "searchable_index.update.finished_at")
    validate_run_file_binding(run_root, update.get("evidence_path"),
                              update.get("evidence_sha256"),
                              "searchable-index update evidence")
    if expected_state == "pass":
        targets = contract["target_scope"]["searchable_index"].get("canonical_work_ids", [])
        require(audit["expected"]["canonical_work_ids"] == targets,
                "searchable-index expected scope differs from contract")
        require(canonical_members(audit["readback"]["observed_canonical_work_ids"])
                == canonical_members(targets)
                and not audit["readback"]["missing_canonical_work_ids"]
                and not audit["readback"]["unexpected_canonical_work_ids"]
                and audit["readback"]["scope_coverage_result"] == "pass",
                "searchable-index scope read-back differs")
        require(audit["expected"]["document_count"] == audit["after"]["document_count"]
                and audit["after"]["error_count"] <= audit["expected"]["error_count_max"],
                "searchable-index count/error Soll/Ist differs")
        require(update.get("operation_result") == "pass"
                and not audit["unexplained_differences"],
                "searchable-index update did not pass cleanly")


def validate_run(run_root, kit):
    run_root = Path(run_root).resolve()
    kit = Path(kit).resolve()
    contract = load_json(run_root / "run_contract.json")
    matrix_path = run_root / "endpoint_gate_matrix.json"
    require(matrix_path.is_file(), "run must preserve endpoint_gate_matrix.json")
    matrix = load_json(matrix_path)
    matrix_index = validate_matrix(matrix)
    require(sha256(matrix_path) == contract["input_artifacts"]["endpoint_gate_matrix"]["sha256"],
            "run matrix hash differs from its contract binding")
    endpoint = contract.get("requested_endpoint")
    require(endpoint in ENDPOINTS, "run has an unknown or empty endpoint")
    independent = contract["audit_policy"]["require_independent_verification"]
    expected_required = resolved_required_gates(matrix_index, endpoint, independent)
    require(contract.get("required_gates_for_endpoint") == expected_required,
            "run required-gate list differs from the matrix")

    completion = load_json(run_root / "run_completion.json")
    require(completion.get("declared_endpoint") == endpoint, "completion endpoint differs")
    require(completion.get("matrix_sha256") == sha256(matrix_path), "completion matrix hash differs")
    require(completion.get("resolved_required_gates") == expected_required,
            "completion required-gate list differs")
    gates = completion.get("gates", [])
    require(set(row.get("name") for row in gates) == set(GATES) and len(gates) == len(GATES),
            "completion gate inventory mismatch")
    gate_by_name = {row["name"]: row for row in gates}
    for name, row in gate_by_name.items():
        required = name in expected_required
        require(row.get("required") is required, f"wrong required flag for gate {name}")
        state = row.get("status")
        require(state in GATE_STATES, f"invalid or missing gate status: {name}")
        if state == "not_applicable":
            require(not required and row.get("blocker_or_na_reason"),
                    f"invalid N/A gate: {name}")
        if state in {"pass", "fail", "blocked"}:
            validate_timestamp(row.get("checked_at"), f"gate {name}.checked_at")
            require(row.get("checker_kind") in {"human", "assistant"},
                    f"missing checker kind: {name}")
            require(isinstance(row.get("independent"), bool), f"missing independence flag: {name}")
            validate_run_file_binding(run_root, row.get("evidence_path"),
                                      row.get("evidence_sha256"),
                                      f"gate evidence {name}")
        if name == "independent_verification" and state == "pass":
            require(row.get("independent") is True, "same-agent work cannot pass independent verification")
    adversarial = gate_by_name["adversarial_audit_executed"]
    checker_capability = contract["capabilities"]["independent_checker"]
    checker_status = checker_capability["status"]
    if (checker_status == "available"
            and adversarial["independent"] is not True):
        raise ValidationError(
            "available independent checker requires independent=true "
            "for adversarial_audit_executed"
        )
    if (adversarial["status"] in {"pass", "fail"}
            and adversarial["independent"] is False):
        require(checker_status == "unavailable",
                "same-agent adversarial work requires independent_checker=unavailable")
        validate_timestamp(checker_capability.get("checked_at"),
                           "independent_checker.checked_at")
        require(checker_capability.get("method"),
                "independent-checker capability lacks its decision method")
        validate_run_file_binding(
            run_root, checker_capability.get("evidence_path"),
            checker_capability.get("evidence_sha256"),
            "independent-checker capability evidence",
        )
    derived = derive_endpoint_status(expected_required, gate_by_name)
    require(completion.get("endpoint_status") == derived, "endpoint_status is not derived from gates")
    if derived == "complete":
        require(checker_status in {"available", "unavailable"},
                "successful closure requires a decided independent-checker capability")
        validate_timestamp(checker_capability.get("checked_at"),
                           "independent_checker.checked_at")
        require(checker_capability.get("method"),
                "independent-checker capability lacks its decision method")
        validate_run_file_binding(
            run_root, checker_capability.get("evidence_path"),
            checker_capability.get("evidence_sha256"),
            "independent-checker capability evidence",
        )
        require(adversarial["independent"] is (checker_status == "available"),
                "adversarial independence differs from the decided capability")
    expected_highest, expected_branches, expected_maturity = derive_completion_dimensions(
        matrix, matrix_index, gate_by_name, independent
    )
    require(completion.get("highest_completed_main_chain_endpoint") == expected_highest,
            "highest_completed_main_chain_endpoint is not derived from gates")
    require(completion.get("completed_branch_endpoints") == expected_branches,
            "completed_branch_endpoints is not derived from gates")
    require(completion.get("workflow_maturity") == expected_maturity,
            "workflow_maturity is not derived from gates")

    csv_index = load_json(kit / "csv_artifacts.schema.json")
    selection_info = validate_selection_snapshot(
        run_root, kit, contract, csv_index, expected_required
    )
    funnel_csv = resolve_artifact(run_root, contract, "funnel_csv")
    screening_json = resolve_artifact(run_root, contract, "screening_records")
    if "screening_funnel" in expected_required:
        require(funnel_csv is not None and funnel_csv.is_file()
                and screening_json is not None and screening_json.is_file(),
                "screening-funnel gate lacks both formal count artifacts")
    if funnel_csv and screening_json and funnel_csv.is_file() and screening_json.is_file():
        spec = csv_schema_for(kit, csv_index, "alle_treffer.template.csv")
        _, csv_rows = read_csv(funnel_csv, spec, allow_rows=True)
        csv_records = [csv_record_to_json(row, spec) for row in csv_rows]
        json_records = load_json(screening_json)
        require(isinstance(json_records, list), "screening_records.json must be an array")
        required_fields = set(load_json(kit / "screening_records.schema.json")["items"]["required"])
        require(all(required_fields <= set(row) for row in json_records),
                "screening_records.json misses required fields")
        require(len(csv_records) == len(json_records), "funnel CSV/JSON count mismatch")
        by_id = {row["canonical_work_id"]: row for row in json_records}
        require(len(by_id) == len(json_records), "duplicate canonical_work_id in screening JSON")
        bases = {row["formal_count_basis"] for row in json_records}
        require(len(bases) == 1, "formal funnel mixes count bases")
        status_field = next(iter(bases))
        require(status_field in {"canonical_status", "effective_status"},
                "invalid formal_count_basis")
        counts = {status: 0 for status in ("E", "P", "I", "U")}
        for row in csv_records:
            other = by_id.get(row["canonical_work_id"])
            require(other is not None, "funnel CSV/JSON canonical ID mismatch")
            require(all(row[key] == other[key] for key in required_fields),
                    f"funnel CSV/JSON field mismatch: {row['canonical_work_id']}")
            require(row["status_axis"] == "funnel", "formal funnel has wrong status_axis")
            formal_status = row[status_field]
            require(formal_status in counts, "formal funnel has an invalid status")
            counts[formal_status] += 1
            if formal_status == "E":
                require(row["exclusion_codes"] and row["decision_reason"]
                        and row["evidence_basis"], "excluded row lacks code/reason/evidence")
            if any(str(role).upper().startswith("POSITIONING")
                   for role in row["literature_roles"]):
                require(formal_status == "E",
                        "POSITIONING_from_search must be a subset of formal E")
        require(sum(counts.values()) == len(json_records),
                "E + P + I + U does not equal the formal funnel row count")
        events_path = resolve_artifact(run_root, contract, "decision_events")
        events = parsed_jsonl(events_path) if events_path and events_path.is_file() else []
        validate_effective_status(json_records, events)
        if "screening_funnel" in expected_required:
            require(all(row[status_field] != "U" for row in json_records),
                    "closed funnel contains unresolved records")
    validate_fulltext_scope(
        run_root, kit, contract, gate_by_name, expected_required, csv_index,
        selection_info, endpoint
    )
    if "reference_manager" in expected_required:
        validate_reference_manager_audit(
            run_root, kit, contract, gate_by_name["reference_manager"], selection_info
        )
    if "searchable_index" in expected_required:
        validate_searchable_index_audit(
            run_root, contract, gate_by_name["searchable_index"]
        )
    return {"status": "ok", "run": str(run_root), "endpoint": endpoint,
            "endpoint_status": derived}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--kit", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--run", type=Path)
    args = parser.parse_args(argv)
    result = {"kit": validate_kit(args.kit)}
    if args.run is not None:
        result["run"] = validate_run(args.run, args.kit)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ValidationError as exc:
        print(f"validation failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
