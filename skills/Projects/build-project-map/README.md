# Build Project Map

Inventory a project and identify where a new contributor should start. Record the sources covered, what was inspected and what could only be linked.

## What to provide

Provide the project root and connected locations in scope. Include an earlier inventory if changes since a previous pass matter.

## What you get

A portable `PROJECT_MAP.md` and `PROJECT_INVENTORY.csv`. For each cloud source, the map shows its entry link, the extent of the check and its date. The CSV keeps stable item identities, observed revisions and your classifications. Local-only projects keep the original eight-column CSV and inventory hash.

## Checking a mixed project

Collect the cloud observations from an authorized read-only listing, following [the observation format](references/cloud-sources.md). In this example the project is in `project/` and `observations.json` sits beside it.

~~~sh
python path/to/build-project-map/scripts/inventory.py build --root project --cloud observations.json
python path/to/build-project-map/scripts/inventory.py sources --inventory project/PROJECT_INVENTORY.csv
~~~

Insert the generated table into the map. A later offline check reads the saved inventory and scans the local files.

~~~sh
python path/to/build-project-map/scripts/inventory.py check --root project
~~~

A check returns 0 for a complete match, 1 for a difference, 2 for an input error and 3 when the checked portion matches but cloud coverage is incomplete. For an online check, supply observations collected during that run with the `--cloud` option. A partial listing retains previously known items. A complete listing can remove items that have left the declared scope.

## Example request

> Map this project folder and its linked documents. Show the entry points and explain which locations you could inspect.

## Installation and reference

To install the current repository version, copy the complete `build-project-map/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code. For a tagged version, the [release downloads](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest) include individual ZIPs for upload to a skill manager.

[Workflow](SKILL.md) · [Map verification](references/verification.md) · [MIT license](LICENSE)

Parts of this README were generated with AI assistance.
