---
name: project-handover
description: "Keeps ongoing projects resumable across chats, platforms and computers. Each session starts from the leading handover file, results are saved outside the chat as soon as they exist, and the session closes by writing a new revision guarded by the base revision. Adds a lean main handover with linked part-handovers and archive files, mirroring, and a fallback for when the computer cannot be reached. Use at the start and at the end of every session on an ongoing project, when project instructions name a handover or context file, for a new chat, to pick up where we left off, to save the current state or write a handover, and when switching platforms."
license: MIT
metadata:
  version: "1.1.1"
---

# Project Handover

Nothing carries over between sessions by itself: no history, no attachments, no access,
no installed skills. What is not at the leading place is missing in the next session, and
an outdated handover does more harm than none. This skill covers starting, saving, closing
and mirroring. What belongs in the handover is decided by the project and the user; project
files with their own rules take precedence.

**Terms.** *Leading handover*: the one file with the project state (for example
`CONTEXT_AND_HANDOVER.md`) at the leading place, usually the synced project folder on the
computer. *Mirror*: copies for other platforms (platform project knowledge, Google Drive, a
repository). They are made from the leading version and never written on their own.
*Part-handover*: a separate file, linked from the main handover, for a longer-running area
(for example a database search). *Archive*: a dated file with older entries moved there
verbatim. *Base revision*: the revision this session last read.

**Language.** The handover keeps the language it is written in. A new handover takes the
language of the user and the conversation.

## 1. Start

1. Read the project instructions (CLAUDE.md, AGENTS.md, project description) and open the
   handover and start file they name. If it is missing, ask for exactly that file and work
   with what is available. Do not invent an earlier state and do not create a second
   handover.
2. Read date, revision and editor in the head line and note the base revision. Then read
   the linked entry points (start, map, delta) as far as the task needs them.
3. If the same file exists in several places, determine the leading copy by its content
   (revision, date in the head, completeness), not by file name or modification time. Name
   the differences.
4. Check the task: the user's current request sets the scope. "Next steps" in old entries
   are hints, not instructions.
5. Before promising anything, check what is really available: reading and writing at the
   leading place, running scripts, the mirror targets. One cheap trial call settles it.

## 2. During the work: save at once

- **Every result that will last** (table, draft, review report, intermediate state) is
  saved as soon as it exists, not at the end and not only in the chat. The place is the
  working folder at the leading place. If it cannot be reached, use the platform's project
  storage (in claude.ai projects under `claude/…`) or a delivered file. Name the place in
  the answer.
- **Package for larger pieces of work:** a folder `<topic>_<editor>_<YYYY-MM-DD>/` with a
  README (task, base, result, checks, limits), the result files, `_tools/` for scripts and
  `_checks/` for checking briefs and reports. Keep the status in the name or the head:
  PROPOSAL, DRAFT, ADOPTED.
- **Long runs** write an intermediate state to a file after every step. Figures are derived
  again from files, not carried forward from memory.
- **Keep proposal and decision apart:** what the user has not confirmed remains a proposal,
  even if it has been implemented.

## 3. Close: write the handover

1. First finish saving the actual results.
2. Re-read the leading handover immediately before writing. If its revision differs from
   the base revision, another session has written. Its state is kept, your own entry goes
   into the current structure (do not restore the old one), and contradictions are named
   as a conflict.
3. The head line follows the project's format, for example:
   `> Updated: YYYY-MM-DD · Revision: <new> · Base revision: <read> · Editor: <editor (platform)> — <what, one sentence>. <what was kept>.`
4. Entry at the top, newest first: `## <topic> — <editor> — <date>`. It stays short and
   contains:
   - the task (who, when, the gist of the wording) and the result with a link to the package
   - the scope and what was explicitly not done
   - the checks (how, with which result), open points and the next entry point
   Details belong in the package README or the part-handover; the entry links to them.
   Touch only the topics you worked on.
5. Check paths and links live before entering them. Figures that mean the same thing must
   agree in the handover, the README and the artefact.
6. Write with protection: `scripts/handover.py write` stops if the head line no longer
   carries the base revision, and reads the result back. While it runs it holds the lock
   on `<file>.lock`; a concurrent writer stops. Keep this sidecar on the same filesystem.
   The operating system releases the lock when the process ends or crashes. A marker
   left by an older helper can be moved aside once all writers have stopped. Before every
   write the helper checks the revision and replaces the destination atomically. If the
   filesystem refuses replacement, close the competing application and retry from the
   current revision. The script reads the head
   line `> Updated: … Revision: …` and its German form `> Stand: … Revision: …`, and keeps
   the language of the existing head; with any other format, apply the same principle by
   hand. With `--after "<title>"` the entry lands after a fixed section, for example
   "Current state". For files on the computer, fetch the file, write it locally and write it
   back with timestamp protection (`expectedMtimeMs`). If that fails, fetch it again, merge
   and write again. After writing back, read the file at the leading place again and confirm
   that the new revision arrived: a write-back can carry an outdated copy.
7. Run updaters the project documents (map, index, compass) only after the handover. Never
   edit generated files by hand.
8. If the session only got its bearings without a new result, revision and timestamp stay
   unchanged.

## 4. Mirror

- Update the mirrors the project keeps only after a successful write at the leading place,
  and do it from the leading version as a whole file.
- Write the platform's project storage once at the end of the session, not after every
  small step; every change there affects all chats in the project.
- Name the mirror state in the entry, for example "Mirrors: project storage ✓, Drive
  pending". What was not carried out does not count as synced.
- If a mirror has gathered changes of its own, report the difference and settle with the
  user which version applies, instead of overwriting it.

## 5. Without the computer (leading place not reachable)

- Say once that the computer cannot be reached (asleep, offline, app closed) and continue
  with what is available. Mirrors may be read but count as possibly outdated; give their
  date.
- Save results in the platform's project storage or as a file, with `_PENDING_` and the base
  revision in the name. File the addition to the handover as a finished Markdown section
  with head line and base revision, marked "awaiting merge".
- Do not start a second leading handover at the mirror.
- In the next session with the computer, first merge what is pending (section 3), then
  update the mirrors, then work on the new task.

## 6. Several assistants at the same time

- Re-read before every write. Revision jumps of several steps are normal.
- Files may be moved or renamed, so check paths live.
- What other assistants report are hints: check the result, not the report.
- If the same task is running in parallel (duplicate files, foreign processes, files
  arriving during the work): stop, report it and take the role that does not collide, for
  example reconciliation and checking.
- Attribute honestly: who did what, and what nobody has done yet.

## 7. Keep the main handover lean

- **The main handover holds what every new chat needs:** head, navigation links, decisions
  and rules in force, current versions and work states, open points, the next entry point
  and the newest entries in short form.
- **Everything else lives in linked files:** package READMEs for the details of a piece of
  work, part-handovers for longer-running areas and a dated archive
  (`<handover>_ARCHIVE_<YYYY-MM>.md` next to the main handover) for older entries.
- **Moving entries out is part of a normal close** once the main handover grows beyond about
  100 KB or 20 entries. First check every section that is to move for anything still in
  force: decisions, open points, current versions, rules. Such points go first, briefly and
  with a link, into the current state of the main handover; sections that are themselves
  the state in force stay.
- **Tool:** `handover.py archive --keep <N> --pin <title> … --to <archive>` (or
  `--move <title> …`) moves whole sections verbatim, links the archive in the head, raises
  the revision and writes the main handover only after the archive has been read back.
  Nothing is deleted. An interrupted run can be repeated with the same arguments; sections
  already in the archive are not added twice.
- Name the restructuring in the entry and in the answer, with the number of sections moved
  and the target. If other assistants work in parallel, merge their new entries first
  (section 3).

## Tool

`scripts/handover.py` in the skill folder (Python 3, standard library only) with the
commands `check`, `write` and `archive` as described above; `python3 handover.py <command>
--help` shows all parameters.
