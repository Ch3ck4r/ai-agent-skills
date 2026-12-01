# The four-block answer

Every sub-task gets the same four blocks. The shape exists to keep two different jobs from contaminating each other: **what the person writes in the exam** and **what they need to understand beforehand**. Merged into one flowing answer, the exam-usable part gets buried in explanation and the person cannot tell what to reproduce under time pressure.

The four elements must stay identifiable. They need not always be four separate headings — a short theory question can combine explanation and pitfalls when the boundary stays clear, and padding a two-mark definition into four labelled blocks helps nobody.

## Template

```
### <exam ID> · Task 4b) — <short topic title> (<marks> marks)

  [AUFGABENSTELLUNG / QUESTION — status: verbatim | reconstructed | paraphrased]

**Model answer**
  <what a full-marks response looks like, at achievable length>

**Explanation and pitfalls**
  <why it is that; mark breakdown; the specific errors that cost points>

**Source**
  <verified course file and the most precise reliable location>
```

Set the question block apart visually — a shaded box with a coloured left bar works well — so the eye can find the boundary between "this is the paper" and "this is the answer" while flicking through.

Include the exam ID in the heading. In a combined document it is what keeps a repeated `1a` unambiguous, and it is what the completeness checker scopes against.

## Block 1 — the question and its wording status

Copy it exactly where you can, including the mark total and any data tables or formulae the question supplies. Two reasons this earns its space: the document becomes usable without the paper beside it, and small wording details ("for the class 'spam'", "using the formula in Figure 1") turn out to matter once you are answering.

Then label how faithful the copy is:

- **verbatim** — wording, data, marks and supplied formulas are reliably legible. Preserve the original language, the tables, and the diagrams.
- **reconstructed** — the printed task was recovered from a scan and some layout or words required interpretation. State the material uncertainty next to the task.
- **paraphrased** — a faithful quotation is impossible or unnecessary. Preserve every scoring verb, input value, constraint, and requested output.

Never merge handwriting or a candidate's answers into the printed question unless the user has explicitly asked for that material to be assessed.

## Block 2 — the model answer

The test is whether someone could write this in the time the marks buy. A 7.5-mark sub-task on a one-mark-per-minute paper is about seven minutes — a sketch plus four or five substantive points, not two pages.

What makes this block work:

**Mirror the question's structure.** If it asks for three things, write three labelled parts. Markers award against a scheme; making each awardable element easy to locate is worth real marks. When a question says "explain the types, discuss the problems of each, and give an example", the answer has a *Problems:* line under every type — not one paragraph where the problems are implied.

**Draw the thing when asked to draw.** Reproduce the course's own diagram, with its labels and arrow directions. A monospace block renders diagrams reliably and keeps alignment; box-drawing characters and arrows work fine.

**Use tables for contrasts.** "Explain the difference between X and Y" is a table: criterion, X, Y. It is faster to write, faster to mark, and it forces the contrast to be explicit rather than implied.

**Show the working on a calculation.** Inputs, formula, substituted values, intermediates, result, and one line of interpretation. On a calculation the marks live in the method.

**State a necessary assumption in one clause** before using it, rather than leaving the marker to guess whether you noticed.

**Keep the course's phrasing for defined terms.** If the lecturer says *Risikoselbstübernahme*, the answer says *Risikoselbstübernahme*. Marking schemes are written against the course's vocabulary.

In a multi-exam compendium, keep every paper independently usable. Repeated questions may have the same answer, but do not replace a paper's answer with "see earlier" — an optional topic index can point at the repetitions instead.

## Block 3 — explanation and pitfalls

This is where the document earns its keep over a bare set of answers. Three things belong here:

**How the marks break down.** Usually inferable: three types sharing 10 marks is about 3.3 each; a question with a sketch and a comparison splits roughly in half. Say it as an estimate, not a fact — but say it, because it tells the person how much to write and where to stop.

**The specific errors that cost points here.** Draw them from the materials rather than inventing them: contrasts the course itself flags as confusable, terms that differ by one word, steps that get merged. Confusing two named frameworks, or answering the planned-change variant of a question when the unplanned-change variant was asked, is the kind of thing that costs whole marks and is entirely preventable by naming it once.

**Important assumptions, convention choices, units, or rounding rules** that the answer relies on.

**A retrieval hook where one exists naturally.** A mnemonic, an ordering, a shape to remember. Do not manufacture these; a forced acronym is noise. When one is genuinely there, it is what survives to the exam.

## Block 4 — source

Deck, slide number, PDF page, and the citation the course gives. This is what makes the whole document checkable — and it is what the person follows when a topic turns out to be weak and they want the full treatment rather than the summary.

Cite at the finest level you actually verified:

1. exact slide plus PDF page, exercise number, chapter section, or official solution item;
2. file plus section/topic where precise pagination is unavailable;
3. a supplementary external source only where course sources are insufficient, labelled as an addition.

Do not invent a page number to make a reference look precise. Where current and historical course materials differ, identify both and say which convention the model answer follows.

See `source-mapping.md` for why slide number and PDF page both need to be there, and for how to establish the offset.

## Length

Let the marks decide. A 5-mark sub-task gets a compact answer and two lines of explanation. A 15-mark calculation gets the full working, a result interpretation, and a pitfalls section longer than the answer itself — because on a calculation the marks live in the method, and the method is what goes wrong.

Do not pad a thin sub-task to match a fat one. Uneven section lengths across a paper are correct when the marks are uneven.
