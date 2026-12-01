# PROJECT_MAP.md template

Fill this structure. Keep `Map status`, `How to use this map`, `Good starting
points`, and `Core elements` near the beginning — a reader who stops after the
first screen should still be oriented.

Omit a section only when it genuinely does not apply, and renumber the
remaining sections consecutively so there are no gaps.

Write UTF-8 CommonMark. Use root-relative paths with `/` for local files and
stable HTTPS entry links for cloud sources.
Preserve exact filenames, folder names, capitalization, languages, and
spelling. Define project-specific abbreviations. Use no absolute paths, no
proprietary link syntax, no agent directives, and no application-specific
instructions.

---

```markdown
# [Project name] — Project Map

> Portable orientation for people and AI systems that may receive these
> documents without the original folder structure.

## 1. Map status

| Field | Value |
|---|---|
| Map format version | `2` for a local-only map, `3` when cloud sources are included |
| Project root represented | `[portable root name]` |
| Project baseline date | `YYYY-MM-DD` |
| Project start date | `YYYY-MM-DD` or `Unknown` |
| Map created | `YYYY-MM-DD` |
| Last verified across the full declared scope | `YYYY-MM-DD` or `Unknown` |
| Latest local scan | `YYYY-MM-DD` or `Not applicable` |
| Included local files / local folders | `[counts]` |
| Included cloud sources / known items | `[counts, if applicable]` |
| Excluded areas | `[root-relative paths or None]` |
| Inventory sidecar | `PROJECT_INVENTORY.csv` |
| Inventory hash (SHA-256) | `[hash]` |
| Hash covers | `[local file identities and hashes, or metadata when hashing was disabled; for mixed projects, also recorded cloud identities and evidence]` |

This map represents the project as of `[baseline date]`. Changes made after
`[last verification date]` may not be reflected.

To check currency, compare the saved inventory with the local files and with
fresh observations of each in-scope cloud source. The saved hash identifies
the recorded evidence. Each source's observation date and extent describe
what was actually verified. Carry the last full-verification date forward
when any source could only be checked in part.

## 2. Project overview

[Purpose, scope, organization, limitations, and important uncertainties.]

### Cloud sources

[For a mixed or cloud-only project, paste the output of `inventory.py sources`
here verbatim, including its two HTML comments. Add a sentence identifying
any source that could not be rechecked on this run. For a local-only project
omit this subsection.]

## 3. How to use this map

- Use **Good starting points** to pick an entry point for a concrete goal.
- Use **Core elements** to find the project's most important documents.
- Use **Folder guide** to understand what each area contains.
- Use **Local hierarchy** for the observed filesystem structure.
- Use **PROJECT_INVENTORY.csv** for local paths and available file metadata,
  cloud source roots, known items and observation dates. Its `area` column groups records by
  project area and its `family` column gives each one a role — source,
  working document, evidence, derived output, deliverable, archive, admin.
  Filter on `family` to find every artifact of a given kind, including ones
  too numerous to list in this map.
- Treat source documents as authoritative wherever they conflict with this map.
- Treat descriptions marked **Inferred** as guidance, not confirmed fact.
- Treat time-sensitive information as valid only for the documented snapshot.

## 4. Good starting points

| Goal | Start with | Continue with | Reason |
|---|---|---|---|

## 5. Core elements

| Path | Role | What it contains | Why it matters | Best used for | Evidence |
|---|---|---|---|---|---|

Leave **Evidence** empty where the classification is unambiguous.

## 6. Folder guide

| Folder | Description | Core contents | Start here when |
|---|---|---|---|

## 7. Local hierarchy

[Exact root-relative hierarchy in a fenced text block, from
PROJECT_HIERARCHY.txt. Above the scale threshold, show the complete top level,
expand substantive areas, summarise repetitive ones, and name every area that
was summarised. State that the full enumeration is in the sidecar.]

## 8. Document groups and relationships

[Related families, version chains, dependencies, sources and derivatives,
deliverables. Mark inferred relationships as inferred.]

## 9. Recommended reading or loading order

[General orientation sequence and task-specific alternatives.]

## 10. Naming, versioning, and interpretation notes

[Ambiguous filenames, abbreviations, mixed languages, version conventions,
snapshot limitations, and uncertain classifications.]

## 11. Excluded material

[Excluded areas with concise reasons.]

## 12. Maintenance

This map is a snapshot, not a guarantee of current contents.

Check currency against the sources described in sections 1 and 2.
Update whenever documents or folders are added, removed, renamed, moved,
replaced, or materially changed.

During an update:

1. compare the sidecar with actual local contents and available cloud observations;
2. update artifact and folder counts and the inventory hash;
3. revise the descriptions, relationships, and starting points the diff
   actually affects;
4. record the dates and extent of the checks completed;
5. preserve the original baseline date unless the map is deliberately
   re-baselined to a newer project state.
```

---

## Degraded variant: no hierarchy available

When the source structure is unavailable — a flat upload set, an archive
without directory entries, loose attachments — use the same template with
these changes:

- `Project root represented`: `Unknown — reconstructed from a flat file set`
- Omit section 7 entirely rather than inventing a tree.
- Replace section 6 with a **Content groups** table: grouping, members,
  what the group appears to be, evidence label.
- Label every structural claim **Inferred** or **Unknown**.
- State in section 2 that folder structure, ownership, and ordering could not
  be recovered, and what that means for anyone relying on the map.
