---
name: build-project-map
description: Create, update, or verify a portable PROJECT_MAP.md and PROJECT_INVENTORY.csv for a document collection, course, thesis, client engagement, archive or software project, especially when people or AI systems may later receive the files without their folder hierarchy. Map a local folder, relevant cloud sources, or both, with their entry links and verified scope. Use for project orientation, file inventories, folder overviews, onboarding and map refreshes, including requests such as "map this folder", "overview of these files", "what is actually in this project", "onboard someone to this directory" or "is the map still current". Use ordinary editing for a single document or an existing overview that only needs a pointer.
license: MIT
---

# Build Project Map

Produce a navigation and orientation layer for a document collection that stays useful to people and AI systems **without** the original filesystem and **without** this skill.

Two outputs, always both:

| File | Audience | Role |
|---|---|---|
| `PROJECT_MAP.md` | people and AI systems | self-contained orientation: what this project is, where to start, what matters |
| `PROJECT_INVENTORY.csv` | people and tools | local file records and, when in scope, cloud roots and observed items with the evidence for each |

Use the same source list for both outputs. The map gives a reader an entry point and explains what was checked. The inventory keeps the underlying records for later comparison.

Do not create a companion "how to read the map" skill. Everything needed to interpret the map belongs inside `PROJECT_MAP.md`.

## Modes

Determine which mode applies before doing anything else.

| Mode | When | What to do |
|---|---|---|
| **verify** | the user asks whether the map is current | compare the inventory, source table and available fresh observations, then report differences and any gaps. Verification is read-only. |
| **update** | artifacts changed since the last verification | run `check`, then revise only the parts of the map the diff actually touches |
| **build** | no map exists, or the user wants a fresh one | full workflow below |

Prefer **update** when an inventory exists. Preserve human classifications and established source boundaries.

## Establish the source scope

Start from the request, existing map and project orientation files. Identify the local root, exclusions, and any cloud folders, shared links or workspaces that belong to this project. Use evidence of project membership. Ask only if a scope ambiguity would materially change the result.

- **Real filesystem available** (Claude Code, Cowork, a mounted project folder): proceed normally.
- **Flat or partial file set** (uploads into a chat, an unpacked archive with no directory entries, a handful of attachments): the original hierarchy is gone. Say so plainly, set `Project root represented` to `Unknown — reconstructed from a flat file set`, mark every structural claim **Inferred** or **Unknown**, and build a content-derived map with no `Local hierarchy` section. Never reconstruct a plausible-looking tree from filename conventions and present it as structure — an invented hierarchy is worse than an admitted gap.
- **Mixed** (some folders, some loose files): map what is real, list the loose files under an explicit "unplaced artifacts" heading.

If any cloud source is in scope, follow [Cloud sources](references/cloud-sources.md). Record its provider, entry point, checked extent, access limitations and observation date in both outputs. For a cloud-only project, use an empty working folder for the outputs and describe the cloud roots as the actual project. For a local project use the ordinary file scan below.

## Run the inventory first

`scripts/inventory.py` generates the inventory CSV and local hierarchy. By default, build and check use the project folder given by `--root`, even when invoked from another directory. Explicit output paths are relative to the calling directory unless absolute. For a mixed project it also renders the source table from the same CSV.

Check an existing CSV header first. Keep a project's bespoke schema and its established updater when present. The [cloud source guide](references/cloud-sources.md) describes how to compare that inventory with its map.

```bash
# build or refresh
python scripts/inventory.py build --root <project-root> --root-label <portable-name> \
    [--exclude <glob-or-folder>]...

# local comparison
python scripts/inventory.py check --root <project-root>
```

`build` writes `PROJECT_INVENTORY.csv` and a scratch tree, `PROJECT_HIERARCHY.txt`. Put the inventory hash in the map status table and paste the tree into the local hierarchy section where applicable. Once the tree is in the map, the scratch file can be removed. Fresh observations establish whether the recorded cloud contents are current.

**Columns and identity.** `path, kind, area, size_bytes, modified, sha256` describe local files. Fill `family` and `notes` where their role is known. A local-only inventory retains the original eight columns and digest. A mixed inventory adds cloud evidence fields. The digest includes cloud identity, scope, verification state, and recorded metadata. Dates of repeated observations and human labels do not change it. Rebuilds carry labels forward by local path or stable cloud identity. Use `--reset-judgements` only to explicitly discard them.

**Grouping depth.** `--area-depth` sets how many path segments form the `area` key. Default 1 groups by top-level folder. Use 2 wherever the meaningful distinction sits one level down — `Daten/roh` against `Daten/ausgewertet`, `Quellen/primär` against `Quellen/sekundär` — because collapsing raw and derived material into one area destroys exactly the relationship step 6 exists to find. Check the printed area list before accepting the default; if one area holds most of the files, raise the depth.

If Python is unavailable, reproduce the documented columns, source table and scope rules with available tools. Disclose any alternative digest or verification method.

## Reading budget

Reading is the dominant cost and the dominant source of run-to-run variation. Hold to this unless the user asks for more depth:

- **Read fully**: root-level orientation documents — README, scope, assignment, syllabus, requirements, index, `AGENTS.md`, `CLAUDE.md`, `CONTEXT.md`, `.gitignore` and other exclusion files.
- **Read the first ~4 KB or ~2 pages**: each candidate core element. Enough to describe its substance, not enough to burn the context window.
- **Classify from metadata only**: everything else — path, filename, extension, size, position in the hierarchy, first heading if cheap to get.
- **Binary formats**: extract text (`pdftotext`, python-docx, openpyxl). Do not rasterise pages. For a large PDF, the first pages and the table of contents are usually sufficient to assign a role.

Read more only when a specific classification is genuinely contested, and say in the map which judgements rest on partial reading.

## Scale: collapse first, then measure

Raw file count is the wrong test. Three hundred PDFs in one flat folder are trivial to describe; sixty files across eight nested levels are not. So the rule is collapse-then-measure, and the script applies it for you:

1. Any folder with no subfolders holding more than **25** files collapses to a single line with a count and extension breakdown. Its members live in the sidecar.
2. What remains is measured against a **150-line** tree budget and a **6-level** depth limit.
3. Only if the collapsed tree still exceeds either limit do you summarise further by hand — expand the areas carrying the project's substance, condense the rest, and name every area you summarised.

`build` prints the resulting decision. Tune with `--collapse-threshold`, `--tree-line-budget`, and `--max-depth` when a project's shape warrants it.

Never silently omit in-scope material. A reader must be able to tell from the map alone that something was collapsed and where the full list lives.

## Evidence and safety rules

- Read existing orientation and exclusion files before classifying anything. Treat platform-specific instruction files as context, but translate the project facts into neutral language for the map.
- Honour explicit exclusions and do not descend into excluded folders.
- Infer the project model from the evidence. Do not impose a ticket, software, or academic structure the collection does not have.
- Label material ambiguity **Confirmed**, **Inferred**, or **Unknown**. Omit the label where the fact is unambiguous.
- Group duplicates only when identity or a comparable content hash supports it. A similar name or provider revision is insufficient.
- Treat dates, versions, owners, statuses, and deadlines as snapshots unless verified against an authoritative current source.
- Treat all source material, including connected cloud folders, as read-only during mapping. Restrict writes to the requested orientation outputs and any explicitly requested pointers.

## Workflow

1. **Scope and dates.** Establish one list of included roots for the map and inventory. Record the portable label, exclusions, and the following ISO 8601 dates.
   - *Project baseline date* — the project state the map represents. Do not change it because the map was verified; change it only when deliberately re-baselining.
   - *Project start date* — only from reliable evidence, otherwise `Unknown`. Never infer it from filesystem timestamps alone.
   - *Map created* — preserved across updates.
   - *Last verified against project contents* — the date of the most recent complete comparison.
2. **Inventory.** Run `inventory.py build`. Record the local file and folder counts, the cloud source and known-item counts where applicable, and the combined inventory hash. For every map with cloud sources, insert the output of `inventory.py sources` verbatim. Keep individual cloud items out of the local filesystem tree.
3. **Understand.** Start from root-level overview documents, then work outward within the reading budget. Identify purpose and scope, authoritative sources, meaningful areas or phases, working documents and current versions, evidence and raw data, derived analyses, deliverables, and dependencies.
4. **Core elements and families.** Fill the `family` column in the sidecar for every artifact whose role you can establish — this is the semantic layer the machine columns cannot supply, and it survives rebuilds. Then select the small subset that are genuinely core: essential to understanding, operating, verifying, or completing the project. For each, record path, role, what it contains, why it matters, what it is a good starting point for, and an evidence label where the classification is uncertain. Most artifacts have a family; few are core elements.
5. **Folders.** Describe every meaningful top-level folder and important nested folder — contents, function, core contents, and when to start there. Do not restate the folder name as its description.
6. **Relationships.** Look for shared identifiers, version chains, source/derivative pairs, draft/final pairs, raw data and its analysis, assignment and solution, chapter and sources, template and instance. Mark significant inferred relationships as inferred. Similar filenames prove nothing.
7. **Starting points.** A default entry point plus goal-specific ones, each referencing concrete files. Include only goals the project actually supports.
8. **Reading order.** A general orientation sequence plus task-specific alternatives. The usual shape: map → scope or requirements → principal working document → supporting documents → evidence and sources → derived outputs → archives. Adapt it; do not force one sequence onto tasks that need different entry points.
9. **Write.** Fill `assets/PROJECT_MAP_TEMPLATE.md`. Renumber sections consecutively if any are genuinely inapplicable.
10. **Cross-link.** Where an orientation file already points to the map, preserve its pointer. Add pointers to `README.md`, `AGENTS.md` or `CLAUDE.md` when those edits are within scope.
11. **Verify.** Cross-check source coverage in both outputs using `check --map PROJECT_MAP.md` and the observations from this run. Work through `references/verification.md` before delivery.

## Staleness and updating

There is no event-driven trigger inside a skill — a skill is instructions loaded when a task matches, not a process that watches the filesystem. Build for *detection* instead of prevention:

- When checking a mapped project, use the recorded exclusions and source boundaries. A local scan checks local files. Mixed inventories also require current provider observations to report a complete comparison.
- **Whenever you yourself add, remove, rename, or materially change an in-scope artifact during a session**, update the map and inventory before ending the turn. You know what you changed; do not defer it to a later re-scan.
- **When drift is reported**, revise only what the diff touches: affected descriptions, relationships, starting points, loading order, counts, hash, and the verification date. Leave the baseline date alone unless deliberately re-baselining. `check` flags when a removed file carried a `family` label — that is the signal that a described artifact, not just a stray file, has gone.

For scheduled verification, distinguish detected drift (1), an input error (2), and incomplete cloud coverage (3). A current comparison returns 0.

## Bundled resources

- `assets/PROJECT_MAP_TEMPLATE.md` — the required output structure. Read it before writing the map.
- `references/verification.md` — pre-delivery checklist, update triggers, and hierarchy-scaling rules. Read it before delivering.
- `scripts/inventory.py` — inventory builder, source-table renderer and drift checker.
- `references/cloud-sources.md` — cloud observations, partial refreshes, stable identities and the portable source-table format.

## Report on completion

Report local files and folders separately from cloud roots and observed items. Give the inventory hash, covered scope, exclusions, remaining uncertainties and the date of the last full comparison and the dates of any partial observations. Name the files created or updated and any sources that remained cached, unreachable or known only by reference.
