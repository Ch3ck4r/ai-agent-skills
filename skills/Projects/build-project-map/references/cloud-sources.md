# Cloud sources in a project map

Use the local inventory for local files. For a named cloud root, use the available
read-only provider connector, an existing export, or the supplied reference. A
synchronised folder establishes local contents. It establishes remote contents
only to the extent that a separate provider observation confirms them.

1. Identify the project entry points from the request, the existing map and its
   orientation documents. Give each in-scope root a stable `source` key. State
   the intended boundary, for example “direct children of Course” or “selected
   readings”. Keep the same boundary when refreshing a key. Exclude unrelated
   account content. Keep an inaccessible, in-scope root as a reference.
2. Collect only the evidence needed for that boundary. Follow all listing pages
   before claiming a complete listing. Record selected children by provider ID
   (or a stable existing item link). A metadata response or a listing of a file
   proves its existence. Use `read` only when its contents were opened. For a
   partial text read, describe the pages or sections actually read.
3. Write the observations to a temporary UTF-8 JSON file outside the project.
   Use the UTC date of the original observation. To report a source as current,
   supply a complete listing obtained during this run and dated today in UTC.
   Import a saved export once with `build --cloud`. Omit `--cloud` during an
   offline check, even for an export created earlier the same day. Use stable
   entry links when available.
   Omit a missing link and explain how to find the item in `coverage`. Keep
   session identifiers, signed download URLs and credentials out of both outputs.
   The script rejects links with signature or token parameters.

| Root verification | Evidence and treatment of previous entries |
|---|---|
| `reference` | An entry link or project reference is known. Its target was not inspected. |
| `metadata` | The provider returned root metadata. Its children were not inventoried. |
| `partial` | Some items were observed. Record the filter, missing pages, subfolders or other limits. Earlier unseen items keep their last observation dates. |
| `listed` | Every page within the declared boundary was observed. Supply all items, including an explicit empty array for a verified empty listing. Missing previous members of this scope are removed. |

Example with a verified list of direct children and a separate link found in
project notes. The sample links and identifiers are fictitious.

```json
{
  "sources": [
    {
      "source": "course-drive",
      "provider": "OneDrive",
      "path": "Course documents",
      "url": "https://example.org/course",
      "coverage": "All direct children; nested folders unopened",
      "observed_on": "2026-11-29",
      "verification": "listed",
      "items": [
        {"item_id": "f-41", "path": "Readings", "kind": "folder", "verification": "metadata"}
      ]
    },
    {
      "source": "archive-link",
      "provider": "Dropbox",
      "path": "Archive",
      "url": "https://example.org/archive",
      "coverage": "Link documented in the project notes; target unopened",
      "observed_on": "2026-11-29",
      "verification": "reference"
    }
  ]
}
```

Within a source, use the actual item name or known relative display path for
`path`. Two drives can contain the same filename. Preserve both observations
unless provider identity or actual content provides evidence for equivalence.
Optional item fields are `url`, `coverage`, provider `revision` and integer
`size_bytes`. Set `sha256` only for bytes actually read and hashed. Other
provider checksums and opaque revisions are not interchangeable with SHA-256.

Run these from the project root, pointing to the installed inventory script.

```bash
python /path/to/inventory.py build --root . --cloud /tmp/observations.json
python /path/to/inventory.py sources --inventory PROJECT_INVENTORY.csv
python /path/to/inventory.py check --root . --map PROJECT_MAP.md --cloud /tmp/observations.json
```

Paste the complete `sources` output, including both boundary comments, into
the map's source section. Translate the surrounding prose as appropriate.
The table gives one entry per included root. The CSV also contains the
individual known items. Its `source` and `item_id` columns identify cloud
records independently of local filenames. The count includes previously
observed items retained during an incomplete refresh. A blank `item_id` names the source
root. Human `family` and `notes` labels follow stable identities on refresh.

With no provider access, omit the source from the observations for this run.
The inventory retains its rows, dates and manual labels. Supplying only an
uninspected reference to a previously verified source also keeps its earlier
evidence. If a listing fails midway, submit `partial` and describe the limitation
in the map. Earlier unseen items retain their individual observation dates.
Keep the last full-verification date for the map during partial and offline runs.
To deliberately exclude a source, pass `--remove-source KEY`. This removes its
inventory records and leaves the source itself untouched.

`check` compares the local files, the supplied cloud observations, and the
map's saved table against its CSV. By default it checks `PROJECT_MAP.md`
beside the inventory. Use `--map` for another location. Exit 0 means that
the compared fields match throughout the declared scope. Exit 1 reports
drift, which takes priority over incomplete coverage. Exit 2 reports invalid
input. Exit 3 means the observed portion matched but some sources were
cached, partially listed, or known only by reference or metadata. A complete
folder listing verifies membership and captured metadata at that depth.

The original eight-column inventories work directly. For a project-specific
schema, keep its existing CSV as the authoritative artifact. Identify its
source keys, entry URLs, item IDs, observation dates, coverage and verification
columns. Use its own updater if available. Otherwise revise those rows in
place under their established rules, retain additional columns and manual
classifications, and compare the list of roots and coverage with the map.
Record that comparison explicitly. Migrate to the standard schema only when
requested, using a separate output and reconciling rows, counts and annotations.
