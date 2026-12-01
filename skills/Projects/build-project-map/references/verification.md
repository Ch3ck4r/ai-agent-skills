# Verification, update triggers, and scaling

Read this before delivering a map or an update.

## Pre-delivery checklist

**Completeness**

- Every included artifact appears in the hierarchy, or in the sidecar with the summarised areas named explicitly.
- Every meaningful folder and every core element has a substantive description — not a restatement of its name.
- Concrete starting points exist for every goal the project actually supports.
- Excluded areas are listed with reasons.

**Accuracy**

- Relative paths and filenames match the sidecar exactly, including capitalization and language.
- The four dates are individually correct: baseline, project start, map created, last verified.
- Counts in the status table match the `build` output.
- The inventory hash in the status table matches the sidecar on disk (`inventory.py hash`).
- The `area` grouping is informative — no single area holds most of the files. If it does, rebuild with a higher `--area-depth`.
- Every core element has a `family` value in the sidecar, and every collapsed folder is named in the map.
- Inferred claims are distinguished from confirmed facts.
- Unresolved uncertainties are documented rather than smoothed over.

**Portability**

- Non-ASCII paths are stored in Unicode NFC. The script does this automatically; if the inventory was built by other means, normalize before hashing or the same project will hash differently on macOS than on Linux or Windows.

- No absolute paths anywhere. Search for `/Users/`, `/home/`, `C:\`, `~/`, and drive letters.
- No vendor-specific link syntax, agent directives, or application-specific instructions.
- No dependency on this skill, on any script, or on the original filesystem to understand the map.
- Project-specific abbreviations are defined in section 10.

**Integrity**

- Re-run `inventory.py check`. Apart from the skill's own outputs, nothing changed.
- No source artifact was renamed, moved, deleted, overwritten, or edited.

## Update triggers

Review and update whenever:

- a file or folder is added, removed, renamed, or moved;
- a document's purpose or status materially changes;
- a new core element or authoritative source appears;
- a working document is promoted to a final deliverable;
- a version is replaced or superseded;
- exclusions change;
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

- included source-artifact and folder counts;
- the inventory hash;
- excluded areas;
- files created or updated;
- unresolved classification uncertainties;
- confirmation that no source artifact changed.
