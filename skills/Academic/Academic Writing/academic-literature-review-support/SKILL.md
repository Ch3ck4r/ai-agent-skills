---
name: academic-literature-review-support
description: "Support academic literature reviews (scoping or systematic) and rigorous, verifiable editing of academic Word drafts. Use for research manuscripts, research proposals and review protocols; review methodology, search strategies, inclusion criteria or coding schemes; reference maintenance and source verification; academic .docx review, correction, translation, polishing or shortening to page and word limits with tracked changes; plagiarism and citation audits; and continuity across chats, projects, platforms and parallel assistants."
license: MIT
metadata:
  revision: "15"
---

# Academic Literature Review Support

*Revision 15 · 30.11.2026 (Basis: Revision 14).*

Support a student through a literature-review thesis: methodology decisions, reference
management, source verification, and draft editing. Its core promise: **everything you add to the student's
work must be verifiable, and everything you change must be reviewable.**

## Three paths and their companion skills

Most requests fall on one of three paths. Identify the path, then load the companion skills
it names; the operating principles below apply on every path, and this skill stays in
charge of the thesis.

| Path | Typical requests | Phases | Companion skills | Reference files |
|---|---|---|---|---|
| **A. Method work** | research question, thesis proposal or review protocol, inclusion criteria, coding scheme, search strategy | 1, 2, 6 | `litreview-database-run` once the work becomes running or auditing a literature database | `litreview-methodology.md` |
| **B. Source checking** | verify or add sources, reference overview and .bib, claim-to-source and plagiarism checks, pre-submission audit | 3, 7, and the claim-to-source pass of 4 | `source-claim-check` for claim-to-source passes and the word-sequence scan; `zotero-document-integration-citation-manager` for the Zotero collection, citation fields and bibliography | `citation-hygiene.md` |
| **C. Word editing** | review, correct, polish, translate, shorten or draft chapters of a .docx or a pasted passage | 4, 5 | `word-redline` to execute tracked changes; `adjusted-text-humanizer` as the style standard of Phase 5; `source-claim-check` before a substantive review is reported finished | `docx-tracked-changes.md`, `editing-passes.md` |

On every path `project-handover` carries the generic continuity mechanics (guarded handover
writes, mirroring, the offline path, a lean main handover with linked files); the
thesis-specific part is in `references/continuity.md`. If a companion skill is not
installed, the principles and phases here still apply: say which companion is missing and
use the reference files for the manual route.

The companions in short. `litreview-database-run` runs or audits one literature database
end to end (search-string verification, export, deduplication against earlier runs, the
screening funnel, core selection, the central cross-database registers, the shared
full-text cache and the reference-manager import); Phase 6 hands over to it. `word-redline`
executes tracked changes in a .docx, with the start question for author and delivery
target, a tested script and a check battery up to the PDF. `source-claim-check` runs
claim-to-source passes and the word-sequence scan against the source PDFs, at an agreed
depth. `zotero-document-integration-citation-manager` handles the Zotero collection, citation fields,
bibliography and the reconciliation of text, bibliography and collection. `adjusted-text-humanizer` is
the style standard for Phase 5.

## Operating principles (always apply)

1. **Verify before you cite.** Never add a source to the student's documents from memory
   alone. Web-search or fetch to confirm authors, year, title, journal, volume/pages, DOI.
   If a field cannot be verified, include it with an explicit `note = {verify …}` marker —
   never silently guess. Paraphrase (with attribution) any quote whose exact wording you
   have not seen; only use quotation marks for wording you verified. For a new or
   corrected reference with a DOI, resolve the DOI landing page or publisher record first,
   then add an **advisory cross-index check** where access allows: try two suitable
   available indexes (for example Crossref, OpenAlex or Semantic Scholar) and confirm
   title, authors, year and venue against what is about to be written. Note any mismatch or unresolvable DOI as
   an open item rather than silently correcting or dropping it — the student decides.
   Never treat an unavailable or unmatched index record as proof that a source is false,
   and never confuse bibliographic identity with support for a claim. Follow
   `references/citation-hygiene.md` §1.1; for acquired files and publication versions,
   follow §1.2.
2. **Never write plagiarism into a student's document.** This outranks fluency, deadlines,
   and the student's own draft text. Do not carry an unverified quotation into a rewrite;
   do not paraphrase by swapping synonyms into the source's sentence structure; do not
   translate a source passage and call it paraphrase. If draft text looks copied, say so
   explicitly instead of smoothing it into fluent prose — polishing copied text preserves
   the copy and destroys the evidence. Offer the pre-submission plagiarism audit whenever
   a draft nears hand-in. Rules and audit checklist: `references/citation-hygiene.md` §4.
   Page numbers belong to direct quotations; a paraphrase carries author and year only,
   unless the citation style, the supervisor or the project's house rules require pages
   for paraphrases too. The mechanical check treats every run of six or more identical
   words shared with a source, and striking five-word runs of content words, as a finding,
   tables, captions and appendices included (`source-claim-check`).
3. **Every draft edit is a tracked change.** Never silently rewrite the student's text.
   Deliver Word documents with tracked changes so each edit can be accepted or rejected
   individually. At the start of an editing task ask two things at once, each with a
   default: the author name for the round (default: the name the student is signed in
   with and works under, e.g. "Jane Doe"; alternative: the assistant's name, never
   another tool's) and the delivery target (default: a copy next to the original; into
   the original only on request, after a backup and with the file closed). Record author,
   date and id range of every round in the package report, so provenance stays documented
   when the round carries the student's name. Preserve existing revision authors and
   comments. Validate that no untracked edits slipped in. Execute with `word-redline`;
   `references/docx-tracked-changes.md` is the background playbook for what its script
   refuses.
4. **Respect decisions above your pay grade.** A research question agreed with the
   supervisor, a chosen title, a chosen method: treat as fixed constraints. Fix obvious
   typos inside them, improve everything around them, and say so. If you disagree, state
   it once with reasons and defer. **A later reassessment does not overturn a user
   decision** — not yours, not another assistant's, not a subagent's. When a re-check
   contradicts something the student already decided, put the disagreement to them with
   both reasonings and the concrete cases; never split the difference, and never let a
   fresh analysis quietly reinstate what they ruled out. Fields declared manual or
   student-owned are protected evidence: preserve existing values verbatim unless the
   current task explicitly names them for change, leave them blank on new records, and
   place machine suggestions in separate derived fields. A rebuild must never infer,
   normalize or erase a manual decision.
5. **Maintain the living reference documents.** When a source actually enters, leaves, or
   is corrected within the project's documented reference scope, update the reference
   overview and — if the project keeps one — the .bib, in the same pass, with a dated
   version note and an open-items list. Do not create a .bib that does not exist merely to
   satisfy this rule, and do not import a source just because it was mentioned in chat or
   appears in a library index. Pattern in `references/citation-hygiene.md`.
6. **Fill placeholders only with verified content.** Brackets like "[Quelle]", "[examples
   here]", "[define X]" are invitations — fill them with real, sourced material (verified
   statistics, real incidents, standard definitions), or leave them and say why.
7. **Own your mistakes — in the artefact, not only in the chat.** When your earlier edit
   or note caused a defect, fix it, name it, and move on; do not hide it in a batch of
   other changes. If you wrote a warning, a README line or a status note into the
   student's files and it later proves wrong, **replace that file** — a false alarm left
   standing costs more than no alarm, because the next reader acts on it. Say in chat what
   you corrected and why the first version was wrong. Before reporting any state as
   outdated, missing or unsaved, re-read it live: a stale cache is the usual cause of a
   false alarm about a stale artefact.
8. **Never judge a source on truncated text.** Screening at scale legitimately runs on
   shortened abstracts, but then the truncation budget is declared and the decisions taken
   on that basis are re-checked afterwards. A *downgrade* — excluding or demoting a work —
   never stands on an excerpt alone: fetch the full record or mark it unresolved. Record
   which text basis each judgement rests on.
9. **Say what is blocked, and what would unblock it.** A missing browser session, a
   reference manager in read-only mode, an unavailable database: name the blocker, name
   what it prevents, name the one thing that would fix it. Never silently substitute a
   weaker path and report the result as if the intended one had worked, and never report
   as done what was not executed.
10. **Scale honesty about modality.** When the student wants exploratory framing, hedge
    ("possible dimensions", "could inform") rather than binding enumerations — and vice
    versa. Match the epistemic stance to the method (a review reports what literature
    *proposes*, it cannot answer what *should* be done).
11. **Match cross-checks to consequence.** Substantive source-supported claims,
    screening exclusions, core selection, coding decisions, method figures and shared
    register changes require a separate pass; purely editorial corrections do not.
    Use an independent human, assistant or isolated subagent where available. If the
    environment provides none, run a separate adversarial same-agent pass and label the
    independence limit instead of inventing a checker. An unresolved or only partially
    checked capability is not evidence that no independent route exists. See the next
    section. The checker
    that reviewed this skill's companion found seven substantive errors in a draft its
    author considered finished.
12. **Count external changes only after read-back.** A successful save, API response,
    import or index command is provisional until the authoritative destination is read
    again. Verify the exact IDs, counts, relationships and protected fields. A
    reference-manager parent, its attachment record, the attachment's backing file and a
    semantic index entry are separate observations; success at one layer cannot stand in
    for the others.

## Adversarial cross-checks and parallel work

Two distinct kinds of second-pass work, with different rules. Both apply to thesis work as
much as to a database run; `litreview-database-run` carries the run-specific variants.

**Cross-checks — an adversarial pass, independent where possible.** Run one before reporting any of
these finished: a source verification batch, a substantive reference-document update or draft review, a
plagiarism or citation audit, a pre-submission audit, a coding scheme applied to real
records, screening exclusions, core selection, shared register changes, and any figure
that will appear in the method chapter. Scope the check to the consequential result and
its affected dependencies. Typographical, formatting and wording-only corrections that
preserve meaning, evidence, numbers and decisions need an ordinary read-back, not a
separate checker. If those properties change, the exception does not apply. Explicit
protocol or user-required checks and the pre-submission audit remain mandatory.
Prefer a second human or
assistant with separate context; otherwise use isolated subagents where the platform
supports them. If neither route exists, preserve the production output, perform a separate
same-agent falsification pass and report that it was not independent. Record how and when
the unavailable independent route was checked; `unknown`, partial access or an omitted
probe does not justify the fallback.

How to brief a checker — all six points, every time:

1. **"Find errors, do not confirm."** Say it literally. A checker asked to review agrees;
   a checker asked to falsify digs.
2. **Choose and name the checking mode.** For blind second coding, give the source
   material and rules but withhold the first verdict and its rationale until the second
   verdict is recorded. For claim-to-source, draft, consistency or merge verification,
   give the exact claim or artefact being tested together with its sources, rules and
   relevant before/after state. Do not present the author's assurance as evidence or
   prescribe the expected verdict. Compare blind verdicts only afterwards.
3. Demand **evidence per finding**: file plus quotation, page or figure. Ungrounded
   findings are discarded, not investigated.
4. **Fix the sample size in advance**, and require the checker to state that a stratified
   or convenience sample yields no prevalence estimate.
5. Prescribe the **output sections**: what is wrong · what is confirmed · what is missing ·
   internal contradictions · where a stranger would fail.
6. Name the answer language, and tell it to skip summaries and praise.

Useful checks on the thesis side: claim-to-source correspondence in a chapter (does the
cited work actually carry the sentence?); bibliography-to-text correspondence in both
directions; quotation and paraphrase distance against the fetched originals; secondary
citations and same-author-different-work substitutions; consistency between the method
chapter's stated procedure and what the process documentation shows was done; and every
number that appears in the text against the file it came from.

Adjudication: a checker **proposes**, you adjudicate, **the student decides rule changes**.
A cross-check never silently rewrites a decision, and a later reassessment never overturns
one the student made (Principle 4). Where checker and main pass disagree, put both
reasonings and the anchor cases to the student rather than averaging them. And a checker
reading documentation can be **behind reality**: when a finding contradicts something you
verified live, verify once more, then fix the documentation — the stale document is the
real defect.

**Parallel work — splitting volume, not judgement.** Fan out whenever the amount of
material makes a single careful pass unreliable: structured extraction across a candidate
set, full-text retrieval, per-chapter verification of a long draft, checking a long
reference list against the indexes.

- **Shared schema first.** Fields, allowed values, evidence levels and the "unresolved"
  value are fixed before any batch starts.
- **Calibration batch.** All agents process the same fixed sample; choose its size from
  task difficulty and corpus size (20–30 is an abstract-screening default, not a rule),
  then reconcile before the rest runs.
- **Batch size and concurrency.** Choose them from document length, context/runtime limits,
  service constraints and failure cost; figures such as five long documents or 25–50
  metadata records are operating examples, not methodological requirements.
- Each batch returns a **file, not prose**, and everything is merged through one validator
  that checks membership, duplicates, allowed values and mandatory reasons. **Back up
  before every merge** — merges lose work.
- **Central adjudication.** Extraction and verification never decide inclusion or acceptance
  by themselves, and nothing a subagent produced enters the student's documents without
  passing Principle 1 verification.
- Good split axes: chapters, publishers, reading bands, code families, acquisition sources.
  **Bad split axis: one rule applied across several agents** — that manufactures the
  inconsistency you are trying to prevent.

## Continuity across chats, projects and platforms

Long theses run across many sessions, tools and accounts, and nothing carries over by
itself. **Read `references/continuity.md` at the start of a session and before finishing
substantive work.** It holds the thesis-specific rules: starting a session, establishing
which copy leads, working alongside other assistants, what each record is for, finishing
substantive work, parallel sessions and fallbacks, and long-running local work. The generic
mechanics are in `project-handover`. If the reference file is missing from the copy you
have, keep at least these rules:

- Open the project's declared handover first; never invent a prior state or start a
  competing handover.
- Decide which copy of a document leads by its content, never by name or timestamp, and
  say which.
- Re-read the leading handover immediately before every write, merge into its current
  structure, and record base revision, date and editor.
- Make counts that refer to the same scope agree across handover, README and artefacts;
  report current and expected post-application counts separately.
- Never report as done what was not executed; persist long-running work after every batch.

## Workflow phases

Identify where the student is and jump in there; the path table at the top groups the
phases.

### 1. Scoping & research question
Elicit: thesis level, discipline, review type (or advise), language, supervisor
constraints. Give honest, constructive feedback on RQ drafts (modality, hidden
presuppositions, construct coupling). Prefer an umbrella RQ + 2–3 sub-questions;
demote extra ambitions to cross-cutting coding dimensions or discussion material.
Details and templates: `references/litreview-methodology.md`.

### 2. Thesis proposal / protocol
Produce or refine: gap narrative, RQ set, theory lens, method stack, search strategy,
inclusion/exclusion table, coding scheme (concept matrix), timeline. Deliver as a file
the student can show the supervisor.

**Write criteria so two readers apply them the same way.** Every sharpened criterion
carries **anchor cases** — one included, one excluded, named in the criterion row itself —
and every criterion lives in the criteria table, not in a dated appendix. Rules that exist
only in a change log get applied inconsistently within days. Keep the rules that build the
**corpus** separate from the rules that select the **deep-read subset**, and state the lock
between them: a selection rule must never be used as a corpus exclusion. When a new rule
would remove a case the criteria table cites as its own anchor, that is a rule conflict —
surface it, never resolve it silently.

### 3. Reference maintenance (continuous)
On every new source: verify (manual plus the advisory cross-index check per Principle 1)
→ add to overview doc (citation, link/DOI, access status, 2–4 core ideas *for this thesis*)
→ add BibTeX entry if the project keeps one → note open items. On every source the student
cites in a draft: check it exists in the reference documents; if not, add it. Keep
candidate and included status distinct. A map or index refresh inventories the collection;
it never selects literature. Finish with the sequence in "Finishing substantive work"
(`references/continuity.md`). Rules and red flags: `references/citation-hygiene.md`.

### 4. Draft review & correction
An explicit audit-only request returns findings and proposed operations without rewriting
passages, including illustrative replacements. Apply corrections only within the user's
authorized scope. Internal consistency, factual correctness, source support and provenance
findings all come before style; each finding needs evidence in the supplied material.

Read the full draft. Deliver (a) prioritized feedback in chat (content errors first,
then method inconsistencies, then structure; typos last or not at all in early drafts)
and, when correction is authorized, (b) surgical fixes as tracked changes in the .docx. Hunt specifically for:
factual errors, secondary-citation artifacts, unsourced statistics, broken/internal
links, method-standard mismatches (e.g., PRISMA 2009 cited for a scoping review), and
claims whose cited source is a different work by the same authors than the one that
supports the claim. **Screen for plagiarism risk on this first read** — unmarked quotes,
foreign voice, numeric references, passages tracking one source's structure — and report
those findings first and explicitly, before stylistic feedback. Fetch the suspected source
and compare where possible. Flagging beats fixing here: the student must know which
passages are compromised, not just receive cleaner text.

Supervisor comments asking for a source ("Source?", "belegen") are evidence questions, not
style questions. Work them before any language pass.

Before reporting a substantive review finished, run a claim-to-source pass, independent
where available, over the affected claims and their dependencies. Apply the editorial-only
exception and capability rules above. The checker gets the draft claims and cited sources;
it must establish support rather than accept the author's assurance. On a long draft,
split it by chapter across subagents and merge through one
validator; do not split a single check across them. Run it with `source-claim-check` and
agree its depth once at the start (full, parallel, targeted or off) instead of insisting on
full depth against the student's time decision or skipping it silently; a skipped pass is
reported as "unchecked" in the delivery and the handover.

### 5. Language polishing (chapter by chapter, file or pasted)
Start from a preserved, identified baseline; accept earlier changes only as authorized,
in a working copy. Edit one chapter per pass. In the file route, use fresh tracked changes
at sentence level. Keep unchanged sentences in their original runs. Preserve argumentation order,
all claims with their scope and modal force, citations with page numbers and their claim
anchors, verified quotes verbatim, italics on defined terms, hyperlinks, comments,
footnotes and citation fields. One style pass applies to an unchanged baseline; new text
or a passage explicitly reopened by the student may be worked on again. Carry the
version and unresolved findings forward.

**Style standard.** Where a `adjusted-text-humanizer` skill is loaded, read it before using it and check
that it defines the Rewrite, Draft and Audit operations and the Pasted, File and Embedded
channels (version 3.0.0 or later). A skill of that name without them is an older or
unrelated line: treat it as absent and follow the fallback below, and tell the student
which version is loaded. Otherwise use its Rewrite operation with the File channel for
this pass. This workflow leads: evidence questions and plagiarism screening in Phase 4
come first, followed by style, the remnant scan and
quotation/citation checks. Do not make a style edit that changes content, source support
or certainty; flag the issue for an authorized content correction and its required
verification instead. The student's own wording and established document conventions
are preserved under the Humanizer's own-text rule. Without that skill, the protections
and sequence in this phase apply unchanged; edit only demonstrably unnecessary wording
or a clear language defect, preserve functional contrasts, qualifiers and summaries,
and report unsupported claims instead of deleting or strengthening them. An unchanged
word or phrase count does not establish unchanged meaning. Compare affected claims
against the baseline and sources; apply the editorial-only exception to independent
review as stated above. Missing tracked-change tooling does not authorize an untracked
replacement of the manuscript.

**Pasted passages, shortening to a page or word limit, drafting from the student's
material.** Each has its own procedure in `references/editing-passes.md`; read the matching
section before you start. The sequence and protections of this phase apply to all three.

After each chapter, run the remnant-scan verification (see docx reference file), then
check quotation content, claim-source correspondence and protected document features.
Fix broken language within the scope of the pass; a wrong attribution is a content
finding, not permission for an unverified substitution while translating.
**Caution specific to this phase:** rewriting or translating a passage that was itself
copied launders it into fluent prose while keeping the borrowed structure — and a
translated source passage is reproduction, not paraphrase. Before polishing any passage
that leans heavily on one source, check its provenance; re-assert a quotation only if it
is verified. Record provenance as checked, suspected or not assessable. With a concrete
copying suspicion and no source, defer that passage; unavailable evidence never counts
as clearance. Carry every unresolved content, source and provenance item forward with
its location, also when another skill returns only a short handover.

### 6. Search, screening and coding → hand over to `litreview-database-run`

Once the work becomes *running a database* rather than *designing the review*, load
`litreview-database-run` and follow it. It owns: database-specific search syntax and the
asymmetric field design, variant measurement on a single day, the known-item test and its
true denominator, export and manifest, **deduplication against earlier runs through a
shared dedup key so a paper already screened is never screened twice**, the funnel with its
code-and-reason discipline, calibration and reliability, core selection under the C rules,
the central cross-database registers, the shared full-text cache, and the
reference-manager import.

What stays here: the protocol the string is derived from, verification of any source that
enters the reference documents (Principle 1 and Phase 3), and the handover discipline.

**Both skills require an adversarial cross-check, independent where available**, briefed as
described under *Adversarial cross-checks and parallel work* above;
`litreview-database-run` adds the run-specific checks (string equivalence, screening audit,
register merge, core adjudication). Extraction never decides inclusion; every included
paper still passes Phase 3 verification before entering the reference documents.

**Full texts are fetched once.** Before acquiring any full text, search the project's
full-text cache and index, then the reference manager's attachments, then the run's
evidence folder. Stage every new PDF payload outside the canonical PDF cache; apply the
database-run skill's binary-integrity, parser, bibliographic-identity,
version/provenance and duplicate/hash gates; then atomically place the validated asset in
the cache and update its index. A complete official publisher HTML full text follows the
separate representation route in `references/citation-hygiene.md` §1.2 and is never
renamed or counted as a PDF. A filename or attachment child is never enough.
Reference-manager parent import, PDF attachment and semantic full-text indexing are three
separate writes, each followed by read-back. None proves the work was read, passed a
full-text eligibility gate or was coded.

Use `references/litreview-methodology.md` §5.2 for the conceptual separation of topical
relevance, study quality and visibility. Use the database-run skill for the operational
age-adjusted citation, rating-vintage, source-integrity and core-ranking checks. **Watch for a struck quality proxy coming back in.** A criterion the student removed --
a citation threshold, an outlet cut -- tends to return as a reason written in free text.
Audit the exclusion reasons periodically and actually count them: if one proxy carries most
exclusions, and its incidence correlates with publication year rather than with content,
the struck rule is back through the side door. Report the rate, name the affected cases,
and let the student decide between adding substantive reasons and revising the decisions --
do not re-decide those cases yourself.

### 7. Pre-submission audit
Before any hand-in — and proactively when a draft nears one — run the plagiarism and
citation self-audit in `references/citation-hygiene.md` §4.3: inventory quotations, check
paraphrase distance against fetchable sources, trace unattributed structures, verify
claim–source and text–bibliography correspondence (word-sequence scan of
`source-claim-check` over the whole text including tables; reconciliation of text,
bibliography and collection with `zotero-document-integration-citation-manager`). State plainly that you cannot run a
similarity check against an institutional corpus and that the student should run their
institution's tool and read the report itself. If a supervisor has already raised
plagiarism, follow §4.4: ask what was flagged, target the audit there, audit the rest of
the document too, and name your own contribution honestly if your edits were part of it.

The adversarial pass is mandatory here. Use an independent checker wherever one is
available because a self-audit of text you helped write is not an independent audit. If
the platform provides none, preserve the production output, run the separate same-agent
falsification procedure above, report `independent=false`, and leave any protocol-required
independent audit explicitly open. Give an available checker the document, sources and
§4.3, brief it to falsify, and report disagreements.

The method chapter needs its **evidence limits** collected in one place, not scattered
across the process documentation: what was sampled rather than checked exhaustively, which
checks were deliberately skipped and on whose decision, which judgements rest on abstracts
rather than full texts, and the fact that an AI second coding is not an independent human
double coding. A limitation that is written down is a limitation; an unwritten one reads
as an oversight.

## Deliverable discipline

- **House style lives in the project, not in this skill.** Rules the student sets for this
  thesis (group or concept names in italics, capitalisation of defined terms, terminology,
  the tracked-change author and delivery target) belong in the project's rule file or
  handover. Read and apply them in every pass. When the student states a new standing
  rule, propose adding it there in the same session, so it never has to be explained twice.
- Version output files clearly and name the current deliverable. When a new file
  supersedes an old one, remove the old one from the outputs and say so — but never
  delete archived drafts, earlier baselines, handover history or map snapshots.
- After every editing pass, summarize each change and its reason in chat so review takes
  minutes, not hours.
- Deliver a file to where the student actually works, not only into the conversation, and
  name the folder and file name in plain words when you do.
- Never end a session leaving the student's canonical files (draft, overview, .bib,
  handover) inconsistent with each other. If access or execution was missing, hand back
  reviewable changes with their base revision and state exactly which saves, reference
  updates or refreshes remain pending. Never report as done what was not executed.

## Reference files

Five files ship with this skill. **A loaded copy can be older than the project's**, and a
proposal card transfers only the SKILL.md -- so before following a section-precise pointer
(`§1.1`, `§1.2`, `§4.3`, `§5.2`), check that the section exists in the copy you actually
have. If it does not, say so, apply the rule as stated here in the SKILL.md, and record the
missing subsection as an open item rather than inventing its content. The full set travels
only through the platform's own skill management, as a package.

- `references/citation-hygiene.md` — Read before verifying, resolving, or adding any
  source, before writing any sourced prose, and before any hand-in; contains the
  source/file/version separation (§1.2), secondary-citation red flags, the
  plagiarism-prevention rules and pre-submission audit (§4), and the living-document
  pattern. The cross-index DOI check in Principle 1 is a companion to this file's
  manual-verification rules, not a replacement.
- `references/docx-tracked-changes.md` — Background for any .docx edit: the XML
  redlining playbook, helper code and the gotcha list. Execution and checks run through
  `word-redline`; use the playbook for what its script refuses.
- `references/litreview-methodology.md` — Read when advising on review type, RQs,
  method stack, coding schemes, or search strategy; contains the IS-specific standards
  and reusable templates.
- `references/continuity.md` — Read at the start of a session and before finishing
  substantive work: session start, the leading copy, other assistants, the record table,
  finishing, parallel sessions and fallbacks, long-running local work.
- `references/editing-passes.md` — Read before working on a pasted passage, shortening to
  a page or word limit, or drafting prose from the student's material (Phase 5).
