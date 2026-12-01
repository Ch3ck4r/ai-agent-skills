---
name: exam-preparation-summary-sheets
description: >-
  Prepare for an exam from course slides and exercise sheets, even when the student
  has not chosen a study-guide format yet. Build or check a course-wide cheat sheet,
  explanatory summary, set of revision notes or coverage audit against learning objectives.
  Use the available scripts, solutions, sample questions and past papers to identify
  what to study. For a worked solution to one exam paper, use past-exam-solutions.
license: MIT
---

# Exam Preparation & Summary Sheets

A good cheat sheet is not a compressed copy of the slides. It reorganises the course around understanding, retrieval, and the tasks the available evidence supports.

Three principles govern the workflow:

1. **Course coverage is always possible.** Slides, scripts, learning objectives, exercises, and official scope statements can support a complete guide even when no past exam exists.
2. **Assessment evidence is optional and labelled.** Past papers strengthen prioritisation when available; their absence must never be filled with invented frequencies, point weights, or question formats.
3. **Teach, then compress.** Explain the idea and method before presenting dense lookup tables or condensed playbooks.

The workflow is capability-based. Detect the document, PDF, image, calculation, and rendering tools available in the current environment. Do not assume Word, LibreOffice, Node, Python, a shell, or any particular AI product. Capability-based does not mean improvisational: once a route is detected, follow the concrete recipe and invariants in the relevant reference.

## Workflow

### Phase 0 — Establish scope and capabilities

If the student mentions slides or exercises that have not arrived, ask them to attach
the materials or identify the course folder. Start with the guide's scope and record
which material is still missing.

Clarify the requested output, intended exam or course version, language, and depth. Inventory the available capabilities before choosing an extraction, calculation, document-generation, or rendering route. Prefer tools already present and do not install software or activate external services without the authority required in the environment.

Calibrate depth before drafting. A comprehensive explanatory guide is intentionally longer than a last-night lookup sheet. As a rough calibration, a one-semester course with about seven substantial topic areas often yields roughly 40–70 pages; this is neither a target nor a cap. Follow the material, do not pad to a number, and do not compress a rich course merely because a shorter document looks tidier.

### Phase 1 — Inventory materials and provenance

Search the course materials broadly and record each source's role and provenance:

- current lecture slides, scripts, readings, and formula sheets;
- learning objectives, module description, syllabus, and official scope announcements;
- exercise sheets, solutions, tutorials, labs, and example questions;
- official sample or mock exams;
- past exams and official solutions, when they exist;
- historical material, other lecturers' versions, or related courses.

Record whether each file is current or historical, exact-course or related, text-based or scanned, complete or partial. Different semesters, lecturers, and institutions are different evidence strengths.

If extraction is sparse or scrambled, inspect the pages visually. Distinguish printed material from handwriting, annotations, and scan artefacts. Read [source-mapping.md](references/source-mapping.md) when materials must be batch-extracted, page-mapped, deduplicated, scanned, image-heavy, or reconciled across versions.

### Phase 2 — Build the confirmed course-coverage contract

This contract exists for every course, regardless of whether past exams exist. Derive the topic inventory from the materials' own structure and map every topic to:

- its source files and verified locations;
- the planned guide chapter;
- evidence such as an official learning objective, lecture treatment, exercise, worked solution, or assessment item;
- any uncertainty, exclusion, version conflict, or missing source.

Visually confirm the contract against the available materials before treating it as proof of coverage. Read [evidence-contract.md](references/evidence-contract.md) for the schema and `scripts/check_coverage.py` for structural validation.

### Phase 3 — Add assessment evidence only when available

If official samples, mock exams, or past papers exist, add an assessment-evidence ledger with stable exam IDs, provenance, task labels, marks when printed, topics, question verbs, and wording confidence.

If no such papers exist, skip this ledger. Do not reduce the course guide's coverage, and do not infer historic frequencies, marks, or exam structure.

Use explicit evidence labels:

- **Official scope:** named in learning objectives, syllabus, or an exam announcement;
- **Practised:** trained in exercises, tutorials, labs, or sample questions;
- **Direct assessment evidence:** present in an official sample, mock, or past exam;
- **Historical assessment evidence:** present in an older paper whose current relevance is uncertain;
- **Inference:** a reasoned prioritisation from course emphasis, clearly identified as inference.

An “exam-relevant” marker must state its evidence class and source. Past-exam markers name the exam, task, and marks when available.

### Phase 4 — Audit coverage and prioritise honestly

Run the audit in [coverage-audit.md](references/coverage-audit.md) before writing. Probe topics that hide in exercise solutions, late-semester materials, image-only slides, secondary lecturers' decks, and cross-cutting tasks.

Prioritise by the strength, recency, and provenance of available evidence. Current official scope and current worked practice may outweigh an old paper from a changed syllabus. Slide count is only a weak fallback signal.

Report omissions and evidence limits plainly. “No past exams were available” is a scope fact, not a defect in the guide.

### Phase 5 — Establish a running thread

Choose a recurring scenario from the course by default and carry it as far as the subject honestly permits. Reuse the same inputs, notation, actors, or case facts so the learner sees one object transformed across chapters instead of relearning a fresh example each time. For descriptive subjects, the running thread may be a recurring case, comparison frame, timeline, or classification specimen rather than a calculation.

If no course example spans the material, invent one only when it improves continuity, label it as an addition, and switch examples explicitly where the running thread stops fitting. Do not weaken the idea to an occasional decorative example, but do not force one scenario through unrelated content either.

### Phase 6 — Write the chapters

Use [document-structure.md](references/document-structure.md). Each substantive chapter should make three things identifiable:

1. the idea and problem the concept addresses;
2. a worked example or concrete illustration with all necessary intermediate steps;
3. an exam/practice application recipe or retrieval scaffold appropriate to the subject.

Adapt the shape to the material. Descriptive subjects may need comparison tables and classification structures instead of procedural algorithms.

### Phase 7 — Execute and verify every calculation

Never publish arithmetic that was only written in prose. Use any reliable calculator, spreadsheet, notebook, symbolic system, or code runtime available in the environment. Keep the verification artifact when practical.

Before calculation-based content, read [numeric-verification.md](references/numeric-verification.md). Check printed intermediates, units, dimensions, domains, rounding, course conventions, and problem-specific invariants. Use an independent method for complex algorithms when feasible and show material alternative interpretations when the sources genuinely conflict.

### Phase 8 — Build using an available document route

Use the user's requested format. If none is specified, prefer an editable office document when one can be created reliably; Markdown or PDF are valid alternatives when better supported.

Word, LibreOffice/OpenOffice, a native document API, `python-docx`, the Node `docx` package, Pandoc, or another available route may all be appropriate. `assets/docx_helpers.js` and `scripts/build_template.js` are optional conveniences when Node and `docx` are already available, not requirements.

Read [docx-build.md](references/docx-build.md) before producing an office document. Select one documented route and execute its build and verification recipe rather than inventing a new pipeline unless the environment genuinely requires another route.

### Phase 9 — Verify before delivery

Perform separate checks:

1. **Coverage:** validate every confirmed topic against the coverage contract and final chapter structure.
2. **Evidence:** verify relevance markers and assessment claims against their recorded sources.
3. **Numbers:** rerun calculations and printed-intermediate checks.
4. **References:** spot-check key definitions, formulas, and disputed conventions against actual files.
5. **Structure:** audit headings, tables, page numbers, repeated headers, language, and accessibility with available tools.
6. **Layout:** render through any available route and inspect every page for ordinary guides. For unusually long documents, inspect a contact sheet of all pages plus every calculation, wide table, diagram, and section boundary at readable resolution.

Where the `source-claim-check` skill is installed, run checks 2 and 4 through it when the guide will be passed on or the user asks for a source check. Give it the guide, the course files and which statement cites which file, at depth **targeted**: definitions, formulas, numbers, relevance claims and disputed conventions are the risk sentences. Its word-sequence scan will flag wording taken over from the slides; in a study guide that is expected and not a finding by itself. Otherwise do both checks by hand as described, and say in the report which route was used.

If no renderer exists, perform structural checks and disclose that visual rendering was not verified. Never imply a check occurred when it did not.

### Phase 10 — Report the result and limits

Tell the user what the guide covers, which evidence modes were available, what was added beyond the materials, and what could not be established. Name contradictions, historical/current differences, scan uncertainty, and any skipped verification step.

## Non-negotiables

**No past exam is required.** A confirmed course-coverage contract is the baseline; assessment evidence enriches it only when available.

**No fabricated relevance.** Never invent likely topics, point weights, recurrence, or exam formats. Label direct evidence, practice evidence, official scope, historical evidence, and inference separately.

**Arithmetic is executed.** Every printed value must be internally consistent and independently plausible.

**Traceability is proportional and honest.** Use precise locations when verified and a coarser file/section reference when that is the finest reliable level.

**Language and notation follow the course.** Explain competing conventions and do not mix them silently.

**Explanation precedes compression.** Reference tables and playbooks are lookup surfaces after the concept and method have been taught.

**Length follows the material.** A compact permitted aid and a comprehensive explanatory guide are different deliverables. Do not silently substitute one for the other; use the 40–70 page calibration only as a plausibility check for a substantial one-semester guide, never as padding.

**Platform independence.** Detect capabilities, avoid hard-coded platform paths, and do not require a particular AI host, office suite, runtime, or shell.

## Closing chapters

End with:

- **Playbook:** one condensed procedure or retrieval scaffold per observed course task type. State whether the task type comes from exercises, official samples, or past exams.
- **Pitfalls:** course-specific mistakes and corrections drawn from solutions, definitions, source conflicts, and genuinely confusable concepts.
- **Evidence and provenance:** materials used, coverage limits, and whether direct assessment evidence was available.

## Reference files

- [evidence-contract.md](references/evidence-contract.md) — course coverage and optional assessment evidence
- [coverage-audit.md](references/coverage-audit.md) — exhaustiveness, prioritisation, and evidence limits
- [source-mapping.md](references/source-mapping.md) — scans, provenance, source precedence, and citation precision
- [numeric-verification.md](references/numeric-verification.md) — executed calculations, units, invariants, and alternative conventions
- [document-structure.md](references/document-structure.md) — chapter template, evidence callouts, and front/back matter
- [docx-build.md](references/docx-build.md) — capability-based document creation and verification

## Optional scripts and assets

- `scripts/check_coverage.py` — validate a confirmed course-coverage contract and its chapter anchors
- `scripts/office_text.py` — reads DOCX and ODT in their current view for the checker; keep it next to `check_coverage.py`
- `scripts/build_template.js` and `assets/docx_helpers.js` — optional Node-based DOCX route when the `docx` package is available
