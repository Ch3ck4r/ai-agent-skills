# Platforms

The skill follows the open Agent Skills standard: a folder with `SKILL.md`, in its head only `name`, `description`, `license`, `compatibility` and `metadata`. Every platform that knows the standard loads it. This file lists what differs per platform.

## Claude Code

- **Location:** personal `~/.claude/skills/decision-help-brief/`, in the project `.claude/skills/decision-help-brief/`. A skill uploaded in claude.ai appears under `~/.claude/skills/synced/`.
- **Call:** `/decision-help-brief docs/phase-2-plan.md Q4 P1`. Claude Code appends the arguments as a line `ARGUMENTS: …`.
- **Skill folder:** stands above the loaded skill as "Base directory for this skill".
- **Start only on command:** in a copy only for Claude Code you can add `disable-model-invocation: true` and `argument-hint: "[plan] [IDs]"` to the head. Both fields are Claude Code extensions. claude.ai rejects a skill with them on upload.
- **Project rules:** `CLAUDE.md`.
- **Live version in Claude Docs:** if the Claude Docs tools are connected, first call `guide` with `topic.index`. Then read the document and the text node with `sinceRev` equal to the snapshot's revision.

## claude.ai

- **Location:** upload as a ZIP with the folder `decision-help-brief/` and `SKILL.md` inside. Only the standard fields are allowed in the head.
- **Call:** in words, such as "Create the decision help brief for phase-2-plan.md, only Q4 and P1".
- **Files:** plan, sources and profile come as uploads or from a connected store. If they are not in the project structure, match them by file name.
- **Plan version:** without git, `--stamp` gives a value `sha256:…`.
- **Result:** as a file to download; name the target path in the project in the report.
- **Live version in Claude Docs:** as under Claude Code, if the tools are connected.

## Codex (CLI, IDE, app)

- **Location:** in the project `.agents/skills/decision-help-brief/`, personal `~/.agents/skills/decision-help-brief/`. Codex reads `~/.codex/skills/` only for older installations.
- **Call:** `$decision-help-brief docs/phase-2-plan.md Q4 P1` or through `/skills`.
- **Skill folder:** shown in the skill list next to the name.
- **Automatic selection:** `agents/openai.yaml` enables implicit invocation for requests to explain a plan's open questions or prepare an answer sheet. An explicit `$decision-help-brief` invocation is also available.
- **Project rules:** `AGENTS.md`.
- **Live version:** usually there is no tool for it. Then write "Live document not checked".

## One repository for Claude Code and Codex

Put the skill once under `.agents/skills/decision-help-brief/` and link it for Claude Code:

```sh
mkdir -p .claude/skills
ln -s ../../.agents/skills/decision-help-brief .claude/skills/decision-help-brief
```

Claude Code follows the link. On Windows, git needs `core.symlinks=true` and the right to create links. Otherwise use a copy and keep it equal to the source.

## Without the check script

If you cannot run commands, check by hand (labels in the brief's language or as set in the profile):

1. Every ID of the plan has exactly one `###` section and exactly one row in the answer sheet. No ID is in the brief that the plan lacks.
2. Every link `#anchor` hits a heading: lower case, spaces as `-`, punctuation removed.
3. No expression from `avoid`; expressions from `negated_only` only negated.
4. Every open item has the eight parts in the given order, a decided one only "Decided", "In short" and "More".
5. Every required note stands with the items that trigger it.
6. No filled-in answer and no "Decided" mark of the old version is lost.
7. The head contains "Plan version `…`".

Write in the report: "Check script not run".
