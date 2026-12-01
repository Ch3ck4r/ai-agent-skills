# Long texts, drafting and thesis work

Supplements the sections "Precedence", "Draft" and "Long texts and theses" in `SKILL.md`. The rules there apply unchanged; this file adds procedure and detail.

## 1 Order of work

For each chapter or section:

1. **Content integrity first.** Internal consistency, factual correctness, citation correctness and source evidence, plagiarism screening. If a thesis or review workflow is in charge, these are its checks. Report any problem of these kinds before a single style finding.
2. **Provenance.** Passages that lean on one source are checked against it. A flagged passage is not polished.
3. **Style pass** with this skill, once per unchanged baseline. New text and passages the user explicitly reopens may be worked on again; carry the version and the open findings forward.
4. **After the pass.** `rewrite_check.py` between the text before and after the pass; the workflow's citation and quotation checks again; `longform_scan.py` for document-level patterns.
5. **Audit only** from then on.

## 2 Drafting from notes

1. **Bound the material.** Notes, excerpts, coding tables, verified reference entries. Nothing outside them enters the draft as a claim. Preserve unspecified roles and sampling units; do not infer people or organisations from a sample size alone.
2. **List the claims before writing**, each with its anchor: source and page, or table row. A claim without an anchor either stays out or appears with a gap marker.
3. **Write from the list,** paragraph by paragraph. Attach a citation only to what that source carries; a citation stretched over a broader sentence is a scope overclaim.
4. **Certainty and scope from the evidence.** Choose the reporting verb from the evidence for the specific claim and its reach: an observation documented within a studied case can be reported plainly (`the shelf log lists two warped boards on the middle rack`), while interpretation, causal explanation and generalization beyond the case need the qualification their evidence allows. Never assign verbs by study design or sample size alone. A finding the material reports with qualifiers keeps them, and several qualifiers in one claim may each carry a different dimension (certainty, extent, frequency, condition, attribution, obligation); remove only a qualifier that duplicates another's meaning and scope.
5. **Paraphrase from understanding.** Do not keep a source sentence's structure and swap its words. Quote only wording verified against the source, in quotation marks and with a page.
6. **Contradictions in the material** (two figures for the same study, a count that differs between notes) go to open points. Do not resolve them by picking one.
7. **Gaps** get a visible marker in the text, `[source needed]` in English or `[Beleg fehlt]` in German, and an open point naming what is missing.
8. **Check.** Audit your draft once against the tiers. With a shell, run `python scripts/rewrite_check.py MATERIAL DRAFT --draft`: it reports citations (by author and year), figures, ranges, legal references, links and quotations in the draft that the material does not contain. Fix each or explain it.
9. **Hand over** to the workflow's independent claim-to-source check.

## 3 Chapter pass on an existing draft

- Start from a clean baseline: earlier tracked changes accepted, as the workflow prescribes.
- Edit sentence by sentence as tracked changes. Leave unchanged sentences untouched; never replace a paragraph to change one clause.
- Preserve argument order, citations with page numbers, verified quotations, italics on defined terms, hyperlinks, comments, footnotes and field codes.
- On the user's own draft, apply the own-text rule: only sentences that carry a strong tell or belong to a cluster.
- Order the change summary as the precedence requires: content problems noticed, then provenance flags, then style changes.

## 4 Document-level patterns

Look across the supplied sections, not only within paragraphs. A repetition or spelling conflict needs occurrences in the available material; mark missing cross-chapter context as not assessed.

- **Openers on one formula:** `This section …` or `In this chapter, we …` at the start of every section. One roadmap per chapter is expected; further ones that only announce can go.
- **Closers on one formula:** `In summary,` `Taken together,` `Overall,` `Zusammenfassend` ending section after section. A summary at the end of a chapter is conventional; at the end of every section it is S2 across the document. Remove the formula, not the content: a closer that states a synthesis, limitation or inference not already made keeps that statement, plainly worded or moved, with an open point if its support is unclear.
- **Transition density:** `Moreover`, `Furthermore`, `Additionally`, `Notably`, `Zudem`, `Darüber hinaus` opening a large share of sentences.
- **Uniform paragraph shape:** every paragraph built as claim, citation, implication, at the same length.
- **Triads** in paragraph after paragraph.
- **Hedge and intensifier density:** the same qualifier on most claims regardless of evidence, or `crucial`, `critical`, `key` spread across many sections.

## 5 Consistency across chapters

- Keep a term list for the document: defined terms, the chosen spelling variety, hyphenation (`decision-making`), capitalization (`AI Act`), abbreviations and where they are first defined. `longform_scan.py --terms FILE` takes one line per term, preferred form first, variants after `|`.
- Report variants the document does not settle (`organizational` next to `organisational`) instead of choosing one.
- Enumerations must match: a text that announces three mechanisms and then describes four has a consistency problem, reported before any style point.

## 6 Conventional signposting in theses

Keep the thesis roadmap and chapter roadmaps, research questions restated where method or discussion refers to them, method statements (`We searched …`), limitation statements and one summary at the end of a chapter. Assessors expect them.

## 7 Working with a thesis workflow

When a thesis workflow skill is loaded, for example `academic-literature-review-support`, it leads. Its review phase (evidence questions, plagiarism screening, claim-to-source) comes before this skill, its language phase uses this skill as the style standard, and its remnant scan and independent checks come after. Its preservation list and tracked-change conventions apply. Where the two disagree, the thesis workflow wins.

## 8 Scripts

- `rewrite_check.py SOURCE DRAFT` when editing: anything added or lost between the two versions. `rewrite_check.py MATERIAL DRAFT --draft` when drafting: only what the draft adds counts as an error; unused material is listed for information. Further material files go after `--material`.
- `longform_scan.py FILE [--terms FILE] [--lang de|en] [--json]` reads Markdown (headings `#`), plain text and .docx (heading styles; tracked deletions are ignored, insertions counted).
- Neither script sees a figure written out in words or a citation paraphrased as "the authors argue". Neither confirms that a claim survived or that a page number belongs to the source it is attached to; that is the workflow's claim-to-source pass. The scan's thresholds are heuristics that point at places to read, and its header states which parts of the file it read.

## 9 Disclosure

Improving the style of a text does not change who wrote it. Whether and how AI assistance must be declared follows the institution's rules; this skill neither replaces nor works around them.
