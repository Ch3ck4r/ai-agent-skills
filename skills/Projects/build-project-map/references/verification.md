# Verification, update triggers, and scaling

Read this before delivering a map or an update.

## Pre-delivery checklist

**Completeness**

- Every included artifact appears in the hierarchy, or in the sidecar with the summarised areas named explicitly.
- Every meaningful folder and every core element has a substantive description — not a restatement of its name.
- Concrete starting points exist for every goal the project actually supports.
- Excluded areas are listed with reasons.
- Every in-scope cloud root appears in both the map and CSV with the same
  source key, provider, entry point, observation date and checked extent.
  Use `inventory.py sources` to produce the comparison table.

**Accuracy**

- Relative paths and filenames match the sidecar exactly, including capitalization and language.
- The four dates are individually correct: baseline, project start, map created, last verified.
- Counts in the status table match the `build` output.
- Keep local file/folder counts separate from cloud roots and observed items.
  State which counts reflect earlier observations. List any unfinished pages,
  unread documents, or unexamined descendants that limit a claim.
- The inventory hash in the status table matches the sidecar on disk (`inventory.py hash`).
- The `area` grouping is informative — no single area holds most of the files. If it does, rebuild with a higher `--area-depth`.
- Every core element has a `family` value in the sidecar, and every collapsed folder is named in the map.
- Inferred claims are distinguished from confirmed facts.
- Unresolved uncertainties are documented rather than smoothed over.

**Portability**

- Non-ASCII paths are stored in Unicode NFC. The script does this automatically; if the inventory was built by other means, normalize before hashing or the same project will hash differently on macOS than on Linux or Windows.

- Use portable relative filesystem paths. Stable HTTPS entry links belong in
  the cloud source table. Keep signed download links and credentials out.
- No vendor-specific link syntax, agent directives, or application-specific instructions.
- No dependency on this skill, on any script, or on the original filesystem to understand the map.
- Project-specific abbreviations are defined in section 10.

**Integrity**

- Run `inventory.py check --map PROJECT_MAP.md` with the same exclusions and,
  where available, this run's cloud observations. Report drift and partial
  coverage separately. An offline check cannot advance a full-verification date.
- No source artifact was renamed, moved, deleted, overwritten, or edited.

## Update triggers

Review and update whenever:

- a file or folder is added, removed, renamed, or moved;
- a document's purpose or status materially changes;
- a new core element or authoritative source appears;
- a working document is promoted to a final deliverable;
- a version is replaced or superseded;
- exclusions change;
- a cloud entry point, agreed boundary, provider revision or accessible scope changes;
- any description, relationship, starting point, or loading order becomes wrong.

Update the hierarchy or sidecar, the affected descriptions, relationships, starting points, loading order, counts, inventory hash, and verification date. Update the **baseline** date only when deliberately representing a newer project state.

## Scaling the hierarchy

Collapse first, then measure. Subfolder-free folders over **25** files collapse to one summary line; what remains is judged against a **150-line** tree budget and **6** levels of depth. The script reports the decision.

If the collapsed tree still exceeds either limit:

- show the complete top-level hierarchy;
- expand the areas carrying the project's substance;
- summarise repetitive, generated, or archival areas;
- name every summarised area explicitly;
- point to `PROJECT_INVENTORY.csv` for the full enumeration.

Never silently omit in-scope material. A reader must be able to tell, from the map alone, that something was collapsed or summarised and where the complete list lives.

## Reporting

Close with:

- local file and folder counts, cloud source and known-item counts, and the date of the last full comparison;
- the inventory hash;
- excluded areas;
- files created or updated;
- unresolved classification uncertainties;
- confirmation that no source artifact changed.
