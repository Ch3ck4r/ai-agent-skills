# Mapping exam tasks to reliable sources

A model solution is only as good as its grounding in the course's own materials, and it must keep three things apart: what the paper visibly asks, what the course currently teaches, and what older or external materials suggest. This file covers getting from a sub-task to the exact page it came from, and the extraction traps that quietly degrade that grounding.

## Contents

- [Inventory and provenance](#inventory-and-provenance)
- [Finding the right deck](#finding-the-right-deck)
- [Image-only content](#image-only-content)
- [Scanned or photographed papers](#scanned-or-photographed-papers)
- [Slide number is not PDF page](#slide-number-is-not-pdf-page)
- [File names lie](#file-names-lie)
- [Source precedence](#source-precedence)
- [Citation precision](#citation-precision)
- [When the materials disagree](#when-the-materials-disagree)

## Inventory and provenance

For every exam and source file, record:

- stable ID and descriptive title;
- year/term and version when known;
- exact course, same examiner elsewhere, related course, or unknown provenance;
- official paper, official solution, student upload, personal scan, or third-party summary;
- text-based, scanned, photographed, annotated, or incomplete;
- current or historical relative to the learner's course.

Do not treat "same topic", "same examiner" and "same current course" as equivalent. They are different evidence strengths, and the difference decides which source wins a conflict.

## Finding the right deck

Search the materials by the terms the question uses, not by the terms you would use for the topic. A question about "the three dimensions of operational alignment" is findable by grepping the extracted text for the distinctive noun; a search for "IT governance" will not find it even though that is the broader area.

Extract every candidate deck to text once, up front, and search across all of them at the same time. Extracting on demand, deck by deck, wastes far more time than the one-off pass.

```bash
mkdir -p txt
for f in materials/*.pdf; do
  pdftotext -layout "$f" "txt/$(basename "${f%.pdf}").txt"
done
grep -ril "operational alignment" txt/
```

Working from a page-per-slide split makes the mapping much easier to keep straight:

```python
pages = open(path, encoding='utf-8', errors='replace').read().split('\f')
for i, page in enumerate(pages, 1):
    if 'alignment' in page.lower():
        print(f"--- page {i} ---\n{page[:1500]}")
```

Record which pages extracted cleanly and which needed visual reading. Sparse text on a page that should carry a model, table, or diagram is evidence of image-only content, not evidence that the content is absent.

If `pdftotext` is not available, any installed PDF library or the platform's own extractor does the same job — the commands above are a working default, not a requirement.

## Image-only content

The most examinable content on a slide is often a picture: a process model, an architecture diagram, a worked table, a labelled figure. Text extraction returns the slide title and the source line and nothing else.

This is a trap because the extracted text looks like a real result. It is very easy to conclude the content is unavailable and reconstruct it from general knowledge of the subject — which produces a plausible diagram that is not the lecturer's diagram, with different labels and sometimes different arrows.

Render the page and look at it:

```bash
pdftoppm -f 14 -l 14 -r 110 -png "lecture.pdf" /tmp/slide
# then read /tmp/slide-14.png as an image
```

Do this whenever a page's extracted text is suspiciously thin relative to its position in the deck, whenever the surrounding narrative refers to a figure, and always for anything the question asks you to sketch.

A useful cue: a page whose extracted text is a heading, a source citation, and a page number is almost always carrying a figure.

If no rendering route exists, say so and do not claim that an image-based convention was verified.

## Scanned or photographed papers

Inspect every relevant page visually when the paper is scanned, photographed, or poorly OCRed. Separate:

- printed question text and supplied figures;
- page furniture, stamps, and scan artefacts;
- highlighting and marginalia;
- handwritten candidate work;
- official annotations or marking comments, where provenance establishes them.

Candidate work is not a source for the model solution unless the user asks for answer checking. Never let handwriting complete an illegible printed value without labelling the assumption.

Assign a wording status per task:

- **verbatim** — reliably legible printed wording and data;
- **reconstructed** — printed task recovered with limited interpretation;
- **paraphrased** — scoring intent and inputs preserved, exact wording not claimed.

State unresolved uncertainty next to the task and again in the final report.

## Slide number is not PDF page

Decks count agenda slides, section dividers, and hidden slides, so the number printed on the slide drifts away from the PDF page number — often by several, and often not by a constant offset across the whole deck.

A citation the person cannot resolve is worth nothing, so give both: *Folie 26 (PDF-S. 25)*.

Establish the mapping mechanically rather than by eye, and never assume the offset is constant without checking it:

```python
import re
pages = open(txt_path, encoding='utf-8', errors='replace').read().split('\f')
for i, page in enumerate(pages, 1):
    lines = [l.strip() for l in page.strip().split('\n') if l.strip()]
    nums = [l for l in lines[-4:] if re.fullmatch(r'\d{1,3}', l)]
    print(i, '->', nums[-1] if nums else '?')
```

Pages that come back `?` are usually the image-only ones — another signal worth following up.

## File names lie

Course materials accumulate across semesters, and the numbering in file names frequently does not match the current sequence. The same topic can appear as `L06_...`, `L07_...`, and `L08_...` in different copies, and a folder named for week 5 can contain the deck labelled `L06`.

Trust the **content and the topic**, never the number in the file name. When several files claim the same topic, compare content hashes before assuming they differ:

```bash
sha256sum materials/**/*.pdf | sort | uniq -w64 -D
```

Byte-identical copies are common and harmless. Genuinely different versions of the same lecture matter a great deal, because they may use different notation — and the person needs to be told which one the course is currently using.

## Source precedence

Use this default order, with explicit justification when the course context requires a different choice:

1. official marking scheme or official solution for the exact paper;
2. current official course slides, exercises, formula sheets, worked solutions, and assigned readings;
3. historical official materials from the same course or examiner;
4. reputable external sources, clearly marked as supplementary.

An old official solution may be authoritative for how *that* paper was marked while current course materials remain authoritative for the notation a student should use now. Show both when the difference matters.

An exercise solution is often a better source than the lecture slide for a calculation-based question, because it shows the method applied end to end with the course's own conventions and intermediate values. When a past paper's calculation matches an exercise, that exercise is the authority on how the marker expects it done. Where a solution sheet and a lecture slide differ in method or notation, report the difference explicitly.

## Citation precision

Cite at the finest level you have actually verified:

1. printed slide number plus PDF page, exercise number plus page, or official solution item;
2. chapter and section;
3. file plus topic/section where pagination is unreliable.

A coarse but correct reference is better than a fabricated exact page. For key formulas, definitions, and disputed conventions, spend the extra effort to reach page-level precision when the source permits it.

Before delivery, verify **every** answer-level citation rather than sampling: the named file must exist, the cited location must exist, and the location must actually support the associated definition, formula, figure, or claim. Reserve spot-checking for a large supplementary index, after the answer-level references have passed.

## When the materials disagree

Two decks with different definitions, a solution sheet contradicting a slide, a printed intermediate that cannot be reproduced from its own inputs — all of these occur in real course material.

Do not smooth them over:

1. name the conflicting files and statements;
2. determine which source has higher authority for this paper and for the current course;
3. use that reading as primary;
4. show a material alternative where a marker could reasonably accept or expect it.

The person will eventually meet the contradictory page themselves, and a document that prepared them for it is far more useful than one that quietly picked a side.
