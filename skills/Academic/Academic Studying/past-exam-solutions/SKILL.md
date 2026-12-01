---
name: past-exam-solutions
description: Work one or more past exam papers into complete, verified model solutions — every sub-task answered at the depth its marks justify, every calculation executed rather than asserted, every claim traced to a specific page of the course's own materials. Use this whenever someone has a past paper, mock exam, or sample paper and wants it solved, worked through, answered, checked, or compared across years — phrasings like "go through this old exam", "solve this past paper", "write a model answer for this", "worked solutions", or "check my answers against the marking scheme". Also use it when someone wants an existing set of solutions audited, suspects an answer is wrong, or wants to know which topics a past paper actually tests. Handles text PDFs, scans and annotated copies, and papers with or without official marking schemes, in any subject and any language. Not for a general course summary when no exam paper is in scope — that is exam-preparation-summary-sheets.
license: MIT
---

# Past Exam Solutions

A past paper is the most valuable object in a course's materials, because it is the only place the examiner says plainly what they will ask for. Solving one well is not the same as summarising the course. The output is answerable to three things at once: the **question as printed**, the **mark allocation**, and the **course's own conventions** — not to general knowledge about the subject.

Four failure modes make solutions worse than useless, and the workflow below exists to prevent each of them.

**A plausible answer that is wrong.** Subjects have conventions, and courses have *their* conventions. A formula that admits two readings will be taught one way by this lecturer. An answer that is textbook-correct but not course-correct loses marks, and the person has no way to detect it.

**A calculation that was written rather than performed.** Prose arithmetic reads convincingly. `2 + 1.155 · (−0.25) ≈ 1.71` looks like a worked step and is wrong. Nothing but execution catches this, and a wrong number that the person memorises is worse than no answer at all.

**A silently incomplete set.** If sub-task 3(c) is missing, the person discovers it in the exam hall. Completeness has to be checked against the paper's own list, not by a feeling of having covered things.

**Invisible uncertainty.** A reconstructed scan, an ambiguous formula, or a historical notation difference is evidence to report, not something to smooth over. A tidy answer that hides what could not be read leaves the person unprepared for the page they will eventually meet themselves.

## Workflow

Phases 1–4 are research. Do not write a single answer until they are done — writing early anchors you on what you can recall about the subject rather than what this course teaches.

### Phase 0 — Inventory the corpus

Before solving anything, list every exam with a stable ID, year/term, source, provenance and file type, and record whether it is text-based, scanned, photographed, annotated, or incomplete.

Record whether each paper belongs to the exact course, another year of the course, the same examiner elsewhere, or only a related course. "Same topic", "same examiner" and "same current course" are three different evidence strengths; do not silently treat them as equivalent.

For a multi-exam set, keep a separate completeness contract per paper and work paper by paper, so each stays independently usable. Repeated labels such as `1a` are scoped by exam ID, never globally. A cross-exam topic index or frequency matrix is a useful optional appendix, but it never replaces a complete solution for each paper.

### Audit route — when checking an existing solution

When the user supplies an existing model solution for review, preserve the source unchanged and audit it before proposing a rewrite:

- compare every task against the confirmed completeness contract and the question actually printed;
- assess the core answer, calculations, citations, and explanatory commentary separately;
- classify findings as a core error, exam-risky caveat, source mismatch, unsupported addition, or optional improvement;
- deliver the review first, and modify the supplied solution only when the user explicitly asks for the edit. Make that edit in a copy and keep the original: in a Word file as tracked changes with the `word-redline` skill where it is installed, otherwise with the available document route, listing every change (location, old, new) in the review when that route cannot track changes.

The verification phases below still apply in audit mode. Phase 7 applies only when the user requests a revised deliverable.

### Phase 1 — Read the paper, including the cover sheet

Find the exam and extract its text. Then read the cover sheet properly, because it contains scoring rules that change what a correct answer looks like:

- Duration, total marks, and marks per task
- Whether every task counts or the best *n* of *m* — and if it's best-*n*, **how the selection is made**. "Only the first three by numbering are marked" is a very different rule from "your best three are marked", and the person needs to know which.
- Permitted aids: calculator, formula sheet, own notes, nothing
- Instructions that carry marks: "state your assumptions", "give an example", "answer in the answer boxes provided", "mark the box if you used the extra pages"
- Whether the paper is bilingual and whether answers may be given in either language

These parameters set the time budget for every downstream decision. Marks per minute is usually the cleanest guide: a 90-minute, 90-mark paper is one mark per minute, so a 7.5-mark sub-task is a 7.5-minute answer — long enough for a sketch and four or five substantive points, not long enough for an essay.

If extraction is sparse, scrambled, or absent, render the pages and read them as images. For scans and photographs, separate printed question text from handwriting, highlighting, stamps and scan artefacts. Candidate handwriting is not a source for the model solution unless the user asks for their answers to be assessed, and it must never quietly complete an illegible printed value.

Mark each task **verbatim**, **reconstructed**, or **paraphrased**, and state material uncertainty instead of inventing missing wording, values, diagrams, or marks. `references/source-mapping.md` covers the extraction commands and the traps.

### Phase 2 — Create and confirm the completeness contract

Enumerate every task and sub-task with its exam ID, label, marks, required data or figures, and wording status. This confirmed list is the **completeness contract** for the whole job: nothing may quietly drop out of it, and Phase 8 checks the finished document against it.

`scripts/check_completeness.py` can seed a contract from readable text, but extraction is heuristic — papers label their tasks in many ways. Compare the generated list against the paper visually and set `confirmed` only after correcting it. For scans, unusual numbering, or multi-exam sets, write the contract by hand. `references/completeness-contract.md` has the schema and the commands.

Do not claim mechanical completeness from parser output alone.

### Phase 3 — Read the question's verbs

The verb is a scoring instruction, and ignoring it is the cheapest way to lose marks that were freely available:

| Verb | What it obliges |
|---|---|
| sketch, draw, skizzieren, zeichnen | An actual labelled diagram. Prose describing a diagram does not score. |
| name an example, nennen Sie ein Beispiel | A concrete example, marked separately from the definition |
| discuss the problems, gehen Sie auf die Probleme ein | A named drawback per item, not just a description |
| explain / erläutern | Reasoning and relationships, not a definition |
| compare, contrast, unterscheiden | An explicit contrast, best carried by a table |
| calculate, berechnen | Inputs, formula, substituted values, intermediates, result, and interpretation — the working, not only the result |

When a question strings several of these together — "explain X, discuss its problems, and give an example" — it is really three sub-questions sharing a mark total. Answer them as separate labelled blocks so the marker can find each one. Making marks easy to award is part of the job.

### Phase 4 — Map each sub-task to the course's materials

For every sub-task, find the specific slides, exercise sheets, or chapters it comes from. Three habits matter here more than anything else in this skill:

**Read the source in this session.** Do not answer from what you know about the subject, however confident you are. The point of a model solution is that it matches *this* course's treatment.

**When text extraction comes back empty, the content is a picture — go and look at it.** Slide decks routinely carry their most examinable content in images: process models, architecture diagrams, worked tables. `pdftotext` returns a title and a source line and nothing else, and it is very tempting to record the content as unavailable and reconstruct it from general knowledge. Render the page and read it instead:

```bash
pdftoppm -f <page> -l <page> -r 110 -png source.pdf /tmp/slide
# then read /tmp/slide-<page>.png as an image
```

This single habit is often the difference between a solution that reproduces the lecturer's diagram and one that invents a plausible substitute.

**Respect source precedence.** Use this default order, adjusting only when the course itself says otherwise:

1. official marking scheme or official solution for that exact paper;
2. current course slides, exercises, formula sheets, worked solutions, and assigned readings;
3. historical materials from the same course or examiner;
4. reputable external material, clearly marked as supplementary.

Current materials determine what the learner should reproduce now; historical material may explain why an old paper uses different notation. Where sources disagree, name the disagreement and justify the primary reading.

Cite at the finest level you actually verified. Printed slide numbers and PDF page numbers drift apart wherever agenda or section-divider slides are counted, and a reference the person cannot find is worth nothing — so cite both: "Folie 26 (PDF-S. 25)". Where pagination cannot be established reliably, file and section is the honest level. Never invent precision. `references/source-mapping.md` covers how to establish the offset once per deck and the other extraction traps.

### Phase 5 — Write each sub-task in four blocks

The same shape every time, because it separates what the person writes in the exam from what they need to understand beforehand. `references/answer-shape.md` has the full template and worked illustrations.

1. **The question, with its wording status.** Verbatim where reliably legible, so the document stands alone without the paper next to it; labelled reconstructed or paraphrased otherwise.
2. **The model answer** — what a full-marks response actually looks like, written at a length that is achievable in the time the marks buy. This is the part the person is trying to be able to reproduce.
3. **Explanation and pitfalls** — why the answer is what it is, roughly how the marks break down, and the specific errors that cost points here. Mark allocation is usually inferable: three items named in the question sharing 10 marks is about 3.3 each.
4. **Where it comes from** — the deck, the slide, the page, the cited source. This is what makes the document checkable, and what the person uses when they want to go deeper on a weak topic.

In a combined document, prefix the heading with the exam ID so repeated labels stay unambiguous. Repeated questions may share an answer, but never replace a paper's answer with "see earlier" — each paper must stay independently usable.

### Phase 6 — Execute every calculation

Never write arithmetic you have not run. Read `references/numeric-verification.md` before doing any calculation-based sub-task — it covers exact arithmetic, units and dimensions, the convention problem, rounding robustness, invariants and independent checks, and the internal-consistency check that catches the most common class of error in worked solutions.

The short version: compute in code, keep the intermediate values, then re-derive the printed answer from the printed intermediates and confirm they agree. For a complex algorithm, re-running the same implementation is not an independent check — use enumeration, a second formula, or a problem-specific invariant.

### Phase 7 — Build the document

A Word document is the default: editable, printable, and what most people revising actually want. Build it with `assets/docx_helpers.js`, which handles the formatting traps — see `references/docx-build.md`. Offer Markdown when the person keeps notes in plain text, or PDF when it will only ever be printed.

If Node and the `docx` package are not available, `docx-build.md` names the fallback routes in order of preference. Do not claim a DOCX or a visual check the available route cannot deliver.

Also worth offering once the solutions exist: a **blank practice version** — the questions plus the mark scheme and a bare procedure skeleton, no answers — so the person can sit the paper under time pressure before reading the solutions.

### Phase 8 — Verify before delivering

Five checks, in this order, none of them optional:

1. **Completeness.** Run `scripts/check_completeness.py` against the finished document, scoped by exam ID. Every sub-task from the confirmed contract must appear.
2. **Numbers.** Every calculation re-run and internally consistent, per Phase 6.
3. **References.** Verify *every* answer-level citation against the actual files — the file exists, the cited location exists, and it actually supports the claim. A reference that points at the wrong slide is worse than none, because it costs the person time and trust. Spot-checking is only acceptable for a large supplementary index, after the answer-level references have passed. Where the `source-claim-check` skill is installed, run this check through it: give it the solution, the course files and which answer cites which file, at depth **targeted** with every answer-level citation named as a risk sentence. Its word-sequence scan will flag wording taken over from the course materials; in a model solution that is expected and not a finding by itself. Without that skill, check each citation by hand as above.
4. **Structure.** Headings, tables, repeated header rows, page numbering.
5. **Layout.** Render the document to images and look at them — see `references/docx-build.md`.

If no renderer is available, do the structural checks and say plainly that visual rendering was not verified. Never imply a verification step occurred when it did not.

### Phase 9 — Report what you found

Say what the document covers, and say plainly what you could not settle. Useful things to surface:

- Reconstructed or partly illegible tasks
- Conventions where the course's own materials are ambiguous or internally inconsistent, and which reading you used
- Historical/current notation differences
- Topics the paper does not test at all — a real signal for how to spend revision time, provided you say it rests on one paper
- Errors you found in existing course, summary, or supplied solution materials, with the evidence
- Sub-tasks where you are less confident, and why
- Any verification step you skipped, and why

## Non-negotiables

**Completeness comes from a confirmed contract, not a regex.** Automation assists enumeration; a visible comparison with the paper establishes the contract.

**Traceability.** Everything in the document is grounded in the course's materials, cited as precisely as you actually verified. Anything you add that is not — an alternative method, a mnemonic, a cross-check — is flagged as your addition when you report back.

**Calculations are executed.** Printed steps and final values must be internally consistent and independently plausible.

**Scans retain provenance.** Printed content, handwriting, reconstruction, and assumptions are never silently blended.

**Language.** Write in the language of the paper and the materials. Keep technical terms in the form the course uses them; do not translate `Eintrittswahrscheinlichkeit` to `probability of occurrence` in a German document, or the reverse.

**Notation.** Use the course's notation even where the field prefers another. If the course itself uses two, cover both and say that mixing them within one answer loses marks.

**Honest confidence.** Where a course's own materials are inconsistent, say so and name the inconsistency rather than smoothing it over. The person is better served by "the slide shows a 6 on a 1–5 scale, which is why that mean looks odd" than by a tidy answer that leaves them confused when they meet the slide.

**One paper is one data point.** Topic weightings and format observed in a single past paper are evidence, not a guarantee. Recurrence across several papers is stronger, and still not a guarantee. Say so wherever you draw conclusions from them.

## Reference files

- `references/completeness-contract.md` — confirmed task manifests and multi-exam scoping
- `references/answer-shape.md` — wording-status labels and the four-block template with worked illustrations
- `references/numeric-verification.md` — executing and checking calculations; read before any calculation-based sub-task
- `references/source-mapping.md` — finding the source of a sub-task, slide-vs-page offsets, image-only content, scans, provenance
- `references/docx-build.md` — building and verifying the document

## Scripts and assets

- `scripts/check_completeness.py` — seed and verify a confirmed completeness contract, scoped per exam
- `scripts/office_text.py` — reads DOCX and ODT in their current view for the checker; keep it next to `check_completeness.py`
- `scripts/build_template.js` and `assets/docx_helpers.js` — the Node/`docx` build route
