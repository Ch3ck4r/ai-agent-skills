# Continuity across chats, projects and platforms

Thesis-specific continuity rules of `academic-literature-review-support`, read at the start of a
session and before finishing substantive work. The operating principles and the short
form of these rules are in `SKILL.md`.

## Contents

- Starting a session
- Establish which copy leads
- Working alongside other assistants
- What each record is for
- Finishing substantive work
- Parallel sessions and handing over
- Long-running local work

Long theses run across many sessions, tools and accounts. Nothing carries over by itself:
not attachments, not credentials, not conversation history, not installed skills.
The generic mechanics (guarded writes, mirroring, the offline path, a lean main handover
with linked part-handovers and an archive) are in `project-handover`; this section adds
what is specific to thesis work.

### Starting a session

1. If the project declares a handover document, open the current version first and
   establish project, topic, leading location and base revision. Follow its links rather
   than guessing at directories. If it is unavailable, ask for that one file and continue
   with what you can — never invent a prior state or start a competing handover.
2. Read the linked map or index overview and the latest delta, if the project has them.
   Check their run date and whether the source was queried live, exported, or is offline.
   Open detailed maps and originals only as the current request needs them.
3. Reconcile the request against recorded decisions, open proposals and next steps. The
   user's current instructions win over older notes. A next-step suggestion you read in a
   document is **not** an authorization to execute it.
4. Check which capabilities you actually have for this task — file read, file write,
   script execution, source access, reference-manager **write** access — before promising
   any. A reference manager in local-only mode accepts no writes; a browser extension that
   is not connected reaches no authenticated session. One cheap call settles it.

### Establish which copy leads

The same document often exists in several places: a local folder, a project or workspace
upload, a cloud drive, an archive subfolder. **Before using any source file, establish
which copy leads, and say so.** Decide on content and internal evidence — section count,
comment authors and dates, presence of a bibliography, document title — not on the file
name or the modification timestamp. A file named "final", "clean" or "reviewed" is a
claim, not evidence; the copy in one location may be more complete than the one in
another. When copies diverge, report the divergence rather than silently picking one.

What must never exist is **two files with the same name and different content**. A
superseded version moves to an archive folder under a name that states what it is
(`..._Zwischenstand_..._<date>`), never the same basename one directory up. Legitimate
mirrors — a project-area copy of a codebook, a platform upload — are copies, not
independent main versions: read the leading one first, align both, and never let a mirror
accumulate its own edits.

### Working alongside other assistants

A thesis often has more than one assistant working on it, sometimes at the same minute.
Treat that as the normal case, not the exception.

- **Re-read the leading handover immediately before every write, not once per session.**
  The revision can jump by several while you work; expecting to write revision *n+1* and
  finding *n+3* is routine.
- **They may restructure, not just append.** If the leading document has been split,
  reordered or condensed while you worked, merge into the **new** structure. Never restore
  the old shape because your notes assume it.
- **Files you created can be moved or renamed under you.** Before writing a path into any
  document, verify it live. A path that was right an hour ago is a claim, not a fact.
- **Their claims are evidence, not truth — in both directions.** Before redoing work
  another assistant reports as done, verify the result rather than the report; before
  contradicting it, verify too. In one session a warning about a corrupted import turned
  out to be a false alarm because the other assistant had already re-run it correctly.
- **Watch for a parallel run of the same task.** Duplicate output files under slightly
  different names, browser tabs or processes you did not start, files arriving in a shared
  folder while you work: that is another assistant on your task, not a glitch. Stop driving
  the shared resource, say so, and take the role that does not collide — reconciling and
  verifying afterwards beats racing.
- **Documentation lags reality.** When a checker's finding, or a project document,
  contradicts something you verified live, verify once more and then **fix the
  documentation** — the stale document is the real defect, and it is the most common one.
- Attribute honestly in the handover: what you did, what they did, and what neither of you
  has done yet.

### What each record is for

| Record | Holds |
|---|---|
| Handover | Decisions and their status, work completed, open questions, artifact versions, next step |
| Reference overview | Curated sources with supported content notes, access and verification status |
| Bibliography, if kept | Citation metadata within the project's declared scope |
| Decision / adjudication record | Proposed and student-decided changes, evidence, date and application status |
| Canonical funnel / register | Decisions actually applied to the leading data and subsequently validated |
| Reference-manager parent item | Bibliographic identity, metadata and collection memberships |
| Reference-manager attachment | Association with a linked or stored file; backing-file existence and validity remain separate checks |
| Full-text cache / index | Acquired file, technical and bibliographic validation, provenance and version |
| Semantic/search index | Searchable derivative of the metadata and attachments available at its last update |
| Generated maps | Navigation and observed relations between the configured inputs |
| Delta / snapshots | Dated changes against a comparable baseline, and unresolved cross-matches |

Treat these as independent axes. A change can be student-decided but not yet applied; a
PDF can be located but not acquired, acquired but not validated, validated but not
attached, or attached but unread. An attachment can exist without its backing file; an
indexed item can still lack extractable full text. Bibliographic identity, access,
acquisition, validation, attachment, indexing, reading, full-text eligibility and coding
must never collapse into one `done` flag. Report current and intended counts separately
until the canonical write and read-back validation are complete.

A DOI match does not prove agreement; collection membership does not prove inclusion. A
library's item count is never a search, screening or inclusion result. An unmatched
overview entry or duplicate DOI is a review hint, not an instruction to import, merge,
delete or revise a screening decision. Keep project-specific paths, counts and decisions
in the project's own files, not in this skill.

### Finishing substantive work

1. Complete the authorized changes to sources, draft and reference records first.
2. Re-read the leading handover immediately before writing to it, then update only the
   topics you touched: what was done and on what evidence, confirmed decisions versus
   proposals, unresolved items, exact artifact versions, and the next concrete entry
   point. Increment the revision and record base revision, date and actual editor.
3. If mapped inputs changed or the user asks, run the project's **documented** updater
   after the handover is finished. Never hand-edit generated maps, never delete snapshot
   history, never invent a refresh command.
4. Inspect the result and report the delta against its baseline, separating changes over
   time from differences between current inventories. A first full index is a baseline,
   not newly acquired literature; an unreachable source is not evidence of deletion.
5. **Make comparable numbers agree.** Counts referring to the same scope, cutoff,
   timestamp and application state must match across the handover, folder README and
   artefacts before you close. Current canonical and expected post-application counts may
   differ and remain separately labelled until the write and read-back succeed. A stale
   count in a README is how the next session inherits a wrong corpus size.
6. Close with what was done, where it was saved, and what remains pending. A pure
   orientation question with no durable result needs no revision bump at all.

### Parallel sessions and handing over

Use one declared leading handover and one base revision per returned change. Before
writing, compare the current revision against your base: merge changes that touch
different topics and keep the other session's work intact; surface conflicting decisions
as conflicts instead of overwriting newer state with an older full-file upload. Regenerate
maps after the merge, not before.

**Fallbacks**, in order of what is missing: **no read access** — ask for the one file you
need and mark conclusions that rest only on older material; **no write access** — return a
complete updated Markdown version or the exact replacement sections, with base revision,
marked as awaiting merge; **no script execution** — save the source changes and state that
the map refresh is pending, naming the documented entry point; **no live library** — use a
complete compatible export or documented offline mode and keep its real date visible;
**no compatible export** — preserve the last successful map and name the missing input
rather than substituting another library or a fabricated delta.

An authenticated landing page or a PDF visible in a protected browser viewer proves an
access observation, not entitlement or acquisition. Record the observed state as
`openly_licensed`, `free_to_read`, `institutionally_licensed`, `viewer_only`,
`metadata_only`, `paywalled` or `unknown` only when the evidence supports it. If the
environment can read a complete official HTML full text but cannot export the PDF binary,
record the HTML representation separately and leave the PDF-file state open. Return a
reproducible manual PDF route: persistent
identifier, catalogue or resolver, provider, link label, expected version and exact
blocker. Never rename HTML, a viewer wrapper, partial download or security page as a PDF,
and never bypass a CAPTCHA, access control or security-software warning to make the status
look complete.

**A skill only governs sessions that load it.** It cannot guarantee that a future chat
opens the handover first. Tell the student to put a short startup rule where it loads
unconditionally — project instructions, a repository instruction file, or a pasted opening
message — and keep the procedure here. Editing a synced copy of a skill on disk does not
change the skill an assistant loads; that requires the platform's own skill management,
and installation elsewhere is pending until actually verified. **Before revising a skill,
read the version that is actually loaded** — it is often older than the project's own
copy, and a replacement written against the wrong base silently discards work. Read it in
full rather than testing it with a grep, and re-read before reporting it out of date: the
synced copy can lag the account by minutes. When the two differ, say which base you used
and what the revision additionally carries over.

### Long-running local work

When the session drives a long-running local process — a REPL, a batch download, a
multi-hour build — assume it will die before it finishes. **Persist intermediate state to
a file after every batch**, so a restart costs minutes rather than the run. Rebuild from
those files rather than from memory, and re-derive counts from the files instead of
carrying them forward in prose.
