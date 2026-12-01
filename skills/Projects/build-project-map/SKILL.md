---
name: build-project-map
description: Create, update, or verify a portable PROJECT_MAP.md plus a mandatory PROJECT_INVENTORY.csv sidecar that reconstruct and explain a document collection's structure, core documents, relationships, and starting points. Use whenever someone wants an orientation layer over a folder or document set — manuscripts, courses, research collections, client engagements, archives, software projects — and especially when people or AI systems may later receive the files without their original folder hierarchy. Trigger on phrasings like "map this folder", "overview of these files", "what is actually in this project", "onboard someone to this directory", "document the project structure", "update the project map", "is the map still current". Also use after files or folders change. Do not use for a single file, one-off "what is this document" questions, or where an existing README or AGENTS.md already orients the project and only needs a pointer.
license: MIT
---

# Build Project Map

Produce a navigation and orientation layer for a document collection that stays useful to people and AI systems **without** the original filesystem and **without** this skill.

Two outputs, always both:

| File | Audience | Role |
|---|---|---|
| `PROJECT_MAP.md` | people and AI systems | self-contained orientation: what this project is, where to start, what matters |
| `PROJECT_INVENTORY.csv` | machines | exact state of every in-scope artifact, with content hashes |

The map explains; the inventory proves. The inventory is what makes an update a cheap diff instead of an expensive re-reading, and what lets any later session check whether the map is still true. Never write one without the other.

Do not create a companion "how to read the map" skill. Everything needed to interpret the map belongs inside `PROJECT_MAP.md`.

## Modes

Determine which mode applies before doing anything else.

| Mode | When | What to do |
|---|---|---|
| **verify** | a map and inventory already exist and currency is in question | run `check`, report drift, stop. Do not rewrite anything unless asked. |
| **update** | artifacts changed since the last verification | run `check`, then revise only the parts of the map the diff actually touches |
| **build** | no map exists, or the user wants a fresh one | full workflow below |

Prefer **update** over **build** whenever an inventory exists. Rebuilding from scratch discards accumulated human judgement in the descriptions for no gain.

## Preconditions: is the hierarchy actually available?

Check this before promising anything. The skill exists because files often arrive detached from their structure — which means the map can only be *built* where the structure still exists.

- **Real filesystem available** (Claude Code, Cowork, a mounted project folder): proceed normally.
- **Flat or partial file set** (uploads into a chat, an unpacked archive with no directory entries, a handful of attachments): the original hierarchy is gone. Say so plainly, set `Project root represented` to `Unknown — reconstructed from a flat file set`, mark every structural claim **Inferred** or **Unknown**, and build a content-derived map with no `Complete project hierarchy` section. Never reconstruct a plausible-looking tree from filename conventions and present it as structure — an invented hierarchy is worse than an admitted gap.
- **Mixed** (some folders, some loose files): map what is real, list the loose files under an explicit "unplaced artifacts" heading.

## Run the inventory first

`scripts/inventory.py` produces the sidecar and the hierarchy block deterministically. Use it rather than enumerating files by hand — structure enumeration is exactly the task an LLM should not do manually, and a hand-built inventory breaks the hash contract.

```bash
# build or refresh
python scripts/inventory.py build --root <project-root> --root-label <portable-name> \
    [--exclude <glob-or-folder>]...

# check an existing inventory against the project (exit 0 = current, 1 = drift)
python scripts/inventory.py check --root <project-root>
```

`build` writes `PROJECT_INVENTORY.csv` and the indented tree in the scratch file `PROJECT_HIERARCHY.txt`, both into the project root given by `--root` whatever the working directory (`--out` and `--tree-out` override this), and prints counts, depth, and `inventory_hash`. `check` reads the inventory from the same place unless `--inventory` names another file. Paste the tree into the map's hierarchy section, delete the scratch file, and put the hash in the map's status table — that single value is what makes staleness detectable later.

**Two kinds of column.** `path, kind, area, size_bytes, modified, sha256` are derived mechanically. `family` and `notes` are yours to fill in during steps 3–4: the artifact family (source, working document, evidence, derived output, deliverable, archive, admin) and any short caveat. The hash covers **only path plus content hash**, so labelling rows never registers as drift and a touched-but-unedited file is not a change. A rebuild carries existing labels forward by path; `--reset-judgements` discards them.

**Grouping depth.** `--area-depth` sets how many path segments form the `area` key. Default 1 groups by top-level folder. Use 2 wherever the meaningful distinction sits one level down — `Daten/roh` against `Daten/ausgewertet`, `Quellen/primär` against `Quellen/sekundär` — because collapsing raw and derived material into one area destroys exactly the relationship step 6 exists to find. Check the printed area list before accepting the default; if one area holds most of the files, raise the depth.

If Python is unavailable, build the inventory with shell tooling in the same column order, sorted by path, LF newlines, and say in the map that the hash came from an alternative method.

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
- Never infer duplication from filenames or sizes. Compare the `sha256` column when duplication matters — the inventory already has it.
- Treat dates, versions, owners, statuses, and deadlines as snapshots unless verified against an authoritative current source.
- Never rename, move, delete, overwrite, or otherwise modify a source artifact. Confirm this at the end by re-running `check`: apart from the skill's own outputs, the hash must be unchanged.

## Workflow

1. **Scope and dates.** Establish the project root, the portable root label, exclusions, and whether an existing map is being updated. Record, separately and in ISO 8601:
   - *Project baseline date* — the project state the map represents. Do not change it because the map was verified; change it only when deliberately re-baselining.
   - *Project start date* — only from reliable evidence, otherwise `Unknown`. Never infer it from filesystem timestamps alone.
   - *Map created* — preserved across updates.
   - *Last verified against project contents* — the date of the most recent complete comparison.
2. **Inventory.** Run `inventory.py build`. Record the counts and the hash.
3. **Understand.** Start from root-level overview documents, then work outward within the reading budget. Identify purpose and scope, authoritative sources, meaningful areas or phases, working documents and current versions, evidence and raw data, derived analyses, deliverables, and dependencies.
4. **Core elements and families.** Fill the `family` column in the sidecar for every artifact whose role you can establish — this is the semantic layer the machine columns cannot supply, and it survives rebuilds. Then select the small subset that are genuinely core: essential to understanding, operating, verifying, or completing the project. For each, record path, role, what it contains, why it matters, what it is a good starting point for, and an evidence label where the classification is uncertain. Most artifacts have a family; few are core elements.
5. **Folders.** Describe every meaningful top-level folder and important nested folder — contents, function, core contents, and when to start there. Do not restate the folder name as its description.
6. **Relationships.** Look for shared identifiers, version chains, source/derivative pairs, draft/final pairs, raw data and its analysis, assignment and solution, chapter and sources, template and instance. Mark significant inferred relationships as inferred. Similar filenames prove nothing.
7. **Starting points.** A default entry point plus goal-specific ones, each referencing concrete files. Include only goals the project actually supports.
8. **Reading order.** A general orientation sequence plus task-specific alternatives. The usual shape: map → scope or requirements → principal working document → supporting documents → evidence and sources → derived outputs → archives. Adapt it; do not force one sequence onto tasks that need different entry points.
9. **Write.** Fill `assets/PROJECT_MAP_TEMPLATE.md`. Renumber sections consecutively if any are genuinely inapplicable.
10. **Cross-link.** If `README.md`, `AGENTS.md`, or `CLAUDE.md` exists, add a single line pointing to `PROJECT_MAP.md` rather than duplicating orientation content across files.
11. **Verify.** Work through `references/verification.md` before delivering.

## Staleness and updating

There is no event-driven trigger inside a skill — a skill is instructions loaded when a task matches, not a process that watches the filesystem. Build for *detection* instead of prevention:

- **At the start of any session that touches a mapped project**, run `inventory.py check`. It is a second's work and it answers "can I trust this map" definitively.
- **Whenever you yourself add, remove, rename, or materially change an in-scope artifact during a session**, update the map and inventory before ending the turn. You know what you changed; do not defer it to a later re-scan.
- **When drift is reported**, revise only what the diff touches: affected descriptions, relationships, starting points, loading order, counts, hash, and the verification date. Leave the baseline date alone unless deliberately re-baselining. `check` flags when a removed file carried a `family` label — that is the signal that a described artifact, not just a stray file, has gone.

For genuine automation outside a session, `check` exits 1 on drift and is safe to wire into a Claude Code `PostToolUse` hook or a scheduled job. That configuration lives in the project's settings, not in this skill.

## Bundled resources

- `assets/PROJECT_MAP_TEMPLATE.md` — the required output structure. Read it before writing the map.
- `references/verification.md` — pre-delivery checklist, update triggers, and hierarchy-scaling rules. Read it before delivering.
- `scripts/inventory.py` — inventory builder and drift checker. Run it; do not reimplement it.

## Report on completion

State the included source-artifact and folder counts, the inventory hash, excluded areas, files created or updated, unresolved classification uncertainties, and confirmation that no source artifact changed.
