---
name: pptx-presentation-workflow
description: "Plans, builds, reworks and reviews presentations (PowerPoint/PPTX slide decks, workshop, kickoff and proposal decks) top-down: overall structure, one key message per slide, then full text and layout one after the other or together slide by slide, with the user's approval after each step. Starts by looking for templates and style guides in the given context. Use whenever slides or a deck are to be planned, built, restructured, aligned with a template, shortened or reviewed, also when a PPTX contains yellow working notes or PowerPoint comments."
license: MIT
compatibility: "Platform-neutral under the Agent Skills standard, written for Claude Code, claude.ai and Codex. The scripts need Python 3 with python-pptx; rendering needs LibreOffice (on Windows alternatively PowerPoint through pywin32) and pdftoppm or PyMuPDF; contact sheets need Pillow."
metadata:
  version: "1.0.3"
  updated: "2026-12-01"
  replaces: "praesentationen-vorgehen (unnumbered)"
---

# PowerPoint Presentation Workflow

This approach applies to every presentation that is created, restructured, aligned or reviewed. The core: **content before form** and **from the big picture to the details** – macro → meso → micro → layout. Every step ends with a gate: the user approves, only then does the work go on.

After the meso approval there are two ways; the choice is made at gate 2: **sequential** (step 3 full text with its own approval, then step 4 layout) or **parallel per slide** (text and layout together for each slide, in batches with one gate per batch). Macro and meso stay free of design either way.

## Ground rules

1. **Do not jump ahead.** Steps 1 and 2 involve no design, no formatting and no cutting to slide length. When working sequentially, this also holds for step 3: layout, cutting and condensing happen only in step 4. Parallel per slide, text and layout are created together, but only after gate 2.
2. **Keep to the gates.** After each step, show the result, name the open points and wait for approval. Parallel per slide, one gate per batch takes the place of gates 3 and 4. Several steps in one go only if the user asks for it explicitly – even then, output structure, key messages and text visibly before a file is created.
3. **Propose the structure first, then work it out.** Never deliver a finished deck unasked.
4. **When in doubt, ask** – bundled (at most three questions per round) and each with your own recommendation, so that the user only has to confirm. Mark what does not block the work as an assumption and carry on.
5. **Protect the originals.** Always work in a copy of the file and save it as a new version (suffix `_v2`, `_v3` …). In existing decks, edit slides only as copies of the original slide; remove originals only after approval.
6. **Language and terms.** Messages to the user follow the language of the user and the conversation. An existing deck keeps its language; a new deck uses the language that the request or the briefing names, otherwise the conversation's. Use the established technical and project terminology. Multilingual decks: agree on one language version (sequentially up to and including gate 3, parallel per slide until the last batch is approved), then translate, then implement or check the layout for all versions.
7. **Sound in substance.** Regulatory and technical statements only with a checked source (article, annex, standard; for facts that change, "as of <date>"). Separate legal text from interpretation, mark questions of interpretation as open points to clarify, never invent article or standard numbers from memory. Mark what is not backed up as "to be verified". Where the `source-claim-check` skill is installed, check the step 3 text with it (in parallel mode each batch) at depth **targeted**, given as Markdown with one paragraph per text zone under its slide ID; otherwise compare each statement with its source yourself.
8. **Discussion decks do not assert.** For alignment meetings, phrase open guiding questions instead of fixed results and mark proposals visibly as "To be discussed".
9. **Use the material that exists:** uploaded files, project documents, templates and style guides (see step 0), screenshots, connected sources and, for current facts, the web. Record the source for each statement.

## Step 0 – Clarify the brief (no gate of its own)

First look for templates and style guides, then derive the rest from the request and the material; ask only about what blocks the work:

- **Templates and style guides:** before anything else, look in the given context for matching templates, master or sample decks and style guides: files attached or named in the conversation, the deck itself and its folder, the project folder and the sources the user has connected for this work. Do not search beyond the given context. List what you found (file · what it is · your proposal) and, in the same round, ask whether the user wants to provide further templates or style guides. If you find nothing, say so and offer the same. Details: `references/templates-and-style.md`.
- **Context & goal (what & why):** What is the deck for, what should it achieve (decision, shared understanding, proposal)?
- **Audience & occasion:** Who is in the room, with what prior knowledge? Is it presented, sent out or used as a discussion deck?
- **Frame:** duration or number of slides, language(s), template (from the search above), date.
- **Way of working (how):** special requirements of the user, including whether to continue sequentially or parallel per slide after gate 2.

If the deck contains a **briefing slide** (yellow boxes "Context & goal", "Proposed structure", "Way of working") or yellow working notes, these are binding: first read them completely with `scripts/working_notes.py`. Put missing information as assumptions at the beginning of step 1 instead of opening a round of questions of your own.

## Step 1 – Macro: overall structure (gate 1)

Goal: the common thread of the whole deck.

Deliver:
- the **common thread in two to three sentences** (starting point → core message → desired reaction),
- a **numbered, hierarchical outline** (chapters → slides, at most three levels); per slide: working title · role in the common thread (half a sentence) · existing material or source,
- notes on gaps, duplicates and slides that should be merged or moved to the appendix,
- assumptions and open questions, including the template chosen in step 0.

Check: logical order, no overlaps between chapters, scope fitting the time frame (guideline: two to three minutes per content slide), a clear opening (for example the goals of the meeting) and close (for example next steps, open discussion).

**No** slide texts, layouts or design ideas yet. → Get approval.

## Step 2 – Meso: key message and structure per slide (gate 2)

Goal: every slide has exactly one message and a clear inner structure.

Deliver a profile per slide:
- **Key message** as an action title – a complete sentence that carries the message, not just the topic,
- **Slide pattern** (for example W-questions grid, process/timeline, matrix, comparison, statement, question–answer; catalogue in `references/slide-patterns.md`),
- **Structure:** zones or blocks with a heading and what each zone is meant to do,
- **References** to other slides instead of repetition.

Check: Can the story be told through the action titles alone? Does each pattern fit its message? → Get approval.

**With the approval, settle the way of working for the rest** – one question with a recommendation:
- **Sequential** (steps 3 and 4): first the full text with its own approval, then the layout. Recommend it when the text has to be agreed first, for example for discussion decks for stakeholder meetings.
- **Parallel per slide** (section "Parallel per slide"): text and layout are created together for each slide, in batches. Recommend it when the visual and the content structure should be planned and optimized together, for example for portfolio or proposal decks.

If the user has already set the way of working (request, briefing slide), do not ask again.

## Step 3 – Micro: full text per slide (gate 3)

Goal: the complete content – what must go on the slide and what should. Parallel per slide, steps 3 and 4 run together for each slide; the section "Parallel per slide" applies to that.

Deliver per slide: title, subtitle if any, and all zones with fully worded text. Mark content as **[Must]** (carries the key message) or **[Should]** (supporting, may be cut in the layout). Give sources for technical statements; speaker notes are optional.

Do not cut here and do not optimize for space – completeness before brevity. Spelling, technical terms and consistency (the same terms for the same things) are already clean at this point. → Get approval. Only then does the design begin.

Output formats for steps 1–3 with examples: `references/slide-patterns.md`, section "Formats of the intermediate results".

## Step 4 – Layout and formatting (gate 4)

1. **Set the template:** existing deck → its master and layouts. New deck → the template chosen in step 0; analyze it with `scripts/analyze_template.py` and take fonts, sizes and colors from its style guide (`references/templates-and-style.md`). If there is still no template, ask once more; without one, build on a neutral 16:9 deck and keep the design plain.
2. **Implement** the approved text: use the template's layouts and placeholders, keep the color coding per topic or pillar consistent. Footer, logo and classification come from the master – do not add anything twice.
3. **Only now condense:** cut [Should] content, keep [Must] content. Clarify cuts that change a statement or affect [Must] content with the user beforehand.
4. **Check:** render the slides and look at them (`scripts/render_slides.py`) and work through the checklist in `references/pptx-build-and-qa.md` – overflow, overlap, contrast, alignment, spelling, consistency. Always check assignments on image slides (for example stakeholders to pillars) visually, never derive them from the order of extracted text.
5. **Hand over:** the PPTX as a new version, plus a short change log (slide | change | reason) and the open points. Change requests come as PowerPoint comments on the slide (section "Feedback through PowerPoint comments"). → Final approval.

Technique (python-pptx, opening `.potx`, removing sample slides, duplicating slides, reading or removing notes and comments): `references/pptx-build-and-qa.md` and `scripts/`.

## Parallel per slide: text and layout in batches

Applies if this way of working was chosen at gate 2. The key messages and slide patterns from gate 2 remain the yardstick; the rules from step 3 ([Must]/[Should], sources) and step 4 (template, condensing, checking) apply to each slide.

1. **Cut batches:** related slides, usually one chapter. The first batch shows the design logic; feedback on it applies to all following batches.
2. **Build each slide directly in the template,** text and layout together. [Should] content may be cut for the layout; clarify cuts that change a statement or affect [Must] content beforehand.
3. **Check each batch:** in substance (ground rule 7), rendered and against the QA checklist. The slide ID from the outline, sources and corrections compared with the source material go into the slide's speaker notes.
4. **Keep a status slide** as a hidden first slide (pattern in `references/slide-patterns.md`). Remove it before handing over the final version.
5. **Every batch is a new version** (`_v0_3`, `_v0_4` … or the deck's versioning scheme). The previous state stays as an interim version. Comments always belong in the newest version; say so at handover.
6. **Handover per batch (gate):** what is new, corrections compared with the source material, deviations from the meso planning (for example key messages shortened to fit on one line) and what the user should check. Format: `references/slide-patterns.md`, "Batch handover".
7. **Before the next batch,** read the feedback (next section) and read the briefing slide and yellow notes in the original again – they are sometimes extended during the work. If there are neither comments nor changes, say so and ask whether to continue.
8. **Finish:** QA checklist across the whole deck so that all batches fit together; remove the status slide and working notes, hand over the final version without comments. Only then further language versions (ground rule 6).

## Feedback through PowerPoint comments

Applies to every designed version the user has: sequentially from gate 4, parallel per slide after each batch.

- The user gives change requests as comments directly on the slide, in the newest version.
- Before the next step, read the user's version afresh, not your own working copy: `python scripts/feedback.py deck.pptx` lists all comments per slide, classic and modern, with replies, author, date and status. With `--compare delivered.pptx` it also shows what the user changed themselves in text, notes, shapes and slides. Take such changes over, never overwrite them.
- Implement each comment or, if a decision is needed, return it as a question with a recommendation. Answer as a table slide | comment | implementation (format in `references/slide-patterns.md`). Do not implement again comments the user has marked as resolved.
- The commented version stays untouched. The new version contains no comments: what was implemented is in the log, what is open is on the status slide or among the open points. If work continues on the user's version, `feedback.py deck.pptx --remove base.pptx` writes a copy without comments.

## Working in existing decks

- **Read first, then act:** capture and render all slides including speaker notes before proposing changes.
- **Yellow boxes are the user's working notes** (fill color `#FFC000`, not rotated), not content. List them completely with `scripts/working_notes.py`, propose the planned implementation for each note, implement after approval and remove them from the final version. Rotated "To be discussed" stamps, on the other hand, are content and stay.
- **Typical notes** (ask about the meaning when in doubt): "Shorter" · "Refer to … slide" (replace the detail with a reference to the named slide) · "To previous slide" (belongs to the previous slide, work it in there) · "= … slide" (role of this slide in the common thread) · "Out" · "TBD" · "Action title" (key message still missing) · "Possibly an additional slide …" (optional, ask). Notes may also be in the deck's language, for example German "Kürzer", "Raus".
- Change only copies of the original slides. Remove ballast (old slides, duplicates, foreign templates) only after approval.
- **Reusing project slides** (for example for proposals or portfolios): neutralize client names, project details and confidential content unless the slide is explicitly a reference.

## Reviewing a deck (feedback to the user)

If the user wants feedback on a deck, in this order:
1. What works – short and concrete, with slide references.
2. Typos as a table: slide | is | should be.
3. Points of substance with reasons (technical precision, gaps, contradictions).
4. Observations without judgement (for example "Pillar X is the only one without a detail slide – intended?").
5. Next steps as options. Do not restructure anything unasked.

## Project context

Keep the Python helpers together when copying the skill. The writers share `scripts/output_paths.py` and require separate destinations for copies, comparisons and renderings.

If there is a `PROJECT_MAP.md` (project map), use it for orientation. If new or renamed files are created, list them at the end as an addendum for the project map; change the map itself only if the user wants that.
