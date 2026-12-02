Parts of this README were generated with LLM-Agents

# Build Project Map

Create a project map that a new contributor can use to find files and entry points. Update it as local files or linked cloud sources change, and record how much of each source was inspected.

[Projects in the skill catalog](https://github.com/Ch3ck4r/ai-agent-skills#projects)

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

## Requirements

The inventory helper uses Python 3. For a live cloud check, supply observations from an authorized listing. An offline check uses the saved inventory.

## Installation

### Command line

From the target project, run the command for your agent with a GitHub CLI version that includes `gh skill install`. To install across your projects, change `--scope project` to `--scope user`.

**Codex**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Projects/build-project-map" --pin 2026-12-02-p1 --agent codex --scope project
```

**Claude Code**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Projects/build-project-map" --pin 2026-12-02-p1 --agent claude-code --scope project
```

### Install by prompt

Paste the prompt for your agent into a local session with access to the project and GitHub.

**Codex**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/build-project-map.zip> and install the complete `build-project-map/` folder under `.agents/skills/` for this project. Ask before replacing an existing copy. Verify that `.agents/skills/build-project-map/SKILL.md` exists and show its path.

**Claude Code**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/build-project-map.zip> and install the complete `build-project-map/` folder under `.claude/skills/` for this project. Ask before replacing an existing copy. Verify that `.claude/skills/build-project-map/SKILL.md` exists and show its path.

### Manual installation

Download [build-project-map.zip](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest/download/build-project-map.zip) from the latest release. Upload it in Claude’s skill manager, or extract the complete `build-project-map/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code. To use the version on `main`, copy the complete skill folder from a checkout into the same location.

For CLI installation from an extracted folder, see the [repository installation guide](https://github.com/Ch3ck4r/ai-agent-skills#installation).

## References

[Workflow](SKILL.md) · [Map verification](references/verification.md)

## License

[MIT license](LICENSE).
