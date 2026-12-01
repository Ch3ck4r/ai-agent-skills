# Coverage audit

The purpose of the audit is to find what a polished-looking summary would otherwise omit. It runs before writing and produces a confirmed topic inventory, source map, chapter map, and an honest statement of evidence limits.

Past exams are optional. The audit must work from course materials alone.

## Step 1 — Confirm the material inventory

List every supplied or published source and classify it:

- official learning objectives, syllabus, module description, and scope announcements;
- current slides, scripts, readings, and formula sheets;
- exercises, solutions, tutorials, labs, and sample questions;
- official mock or sample exams, when available;
- past exams and official solutions, when available;
- historical, related-course, student-authored, or external material.

Record provenance, version, current/historical status, and whether extraction was complete. Inspect scans and image-only pages visually. A file that cannot be extracted is still part of the inventory.

## Step 2 — Derive topics from the course

Build the topic list from the material structure rather than prior subject knowledge:

- learning-objective and syllabus headings;
- slide-deck tables of contents and section dividers;
- script chapters;
- exercise-sheet and tutorial titles;
- formula-sheet groupings;
- official assessment scope statements.

Prior knowledge may help recognise synonyms, but it must not silently add a generic textbook chapter that this course does not teach.

## Step 3 — Probe the hiding places

Check explicitly for:

**Content unique to one lecturer or semester.** Determine whether it belongs to the current course or is historical context.

**Topics present only in solutions or tutorials.** These are practice evidence even when no lecture slide is dedicated to them.

**Later chapters.** Thin late-semester slides do not prove exclusion. Look for official scope or exercise evidence.

**Image-only content.** Models, process diagrams, annotated tables, and worked examples often disappear from text extraction.

**Applied/tooling content.** Do not assume it is irrelevant; check objectives, exercises, and official scope.

**Cross-cutting tasks.** Comparisons or design decisions that span chapters need an explicit synthesis section or playbook entry.

**Assessment-only topics, when papers exist.** Map them back to current material or mark them as historical/unresolved rather than blindly adding old content.

## Step 4 — Classify evidence without inventing it

Use these classes consistently:

- **Official scope:** explicit learning objective, syllabus item, formula-sheet inclusion, or official announcement.
- **Practised:** exercise, tutorial, lab, worked solution, or sample question.
- **Direct assessment evidence:** official mock, sample exam, or past exam.
- **Historical assessment evidence:** an older paper whose syllabus relevance may have changed.
- **Inference:** a reasoned judgement from emphasis or repetition, labelled as inference.

Without past exams, the first two classes still support a complete, useful guide. Do not manufacture points, frequency, or predicted task formats.

## Step 5 — Prioritise by evidence strength and recency

There is no universal numeric weighting. Consider:

1. current official scope and explicit learning objectives;
2. current worked practice and exercise recurrence;
3. current official samples or mocks;
4. past-exam recurrence adjusted for age, provenance, and syllabus stability;
5. emphasis and repetition in current teaching materials;
6. slide count as a weak fallback signal.

An old 15-point question may be less relevant than a current learning objective if the course changed. Conversely, a repeatedly practised method deserves substantial treatment even without past papers.

## Step 6 — Complete the coverage matrix

For each topic, record:

| Topic | Planned chapter | Official scope | Practice evidence | Assessment evidence | Limits/conflicts |
|---|---|---|---|---|---|
| Example topic | 4 | Learning objective 3 | Exercise 2, tasks 1–3 | None available | No past papers supplied |

Use `references/evidence-contract.md` for the machine-readable version. Run `scripts/check_coverage.py` against the finished guide to catch a topic whose chapter anchor disappeared.

## Step 7 — Report gaps and limits

Name missing or weakly supported areas before or alongside the guide. State what could not be checked, such as oral scope changes, excluded published material, missing solutions, or absence of past exams.

If an earlier summary missed a topic, name the gap and why it mattered. Do not quietly repair it while leaving the learner unaware that their previous mental model was incomplete.
