# Course-coverage and assessment-evidence contract

The course-coverage contract is a confirmed manifest of what the guide must cover and why. It exists even when there are no past exams. Assessment evidence is an optional layer inside the same contract.

## Contract format

Use JSON so validation needs only a standard Python interpreter:

```json
{
  "version": 1,
  "confirmed": true,
  "materials": [
    {
      "id": "slides-01",
      "type": "lecture-slides",
      "title": "Introduction",
      "source": "01-introduction.pdf",
      "provenance": "current-course",
      "current": true,
      "format": "text-pdf"
    },
    {
      "id": "exercise-01",
      "type": "exercise-solution",
      "title": "Exercise 1 with solutions",
      "source": "exercise-01-solutions.pdf",
      "provenance": "current-course",
      "current": true,
      "format": "scan"
    }
  ],
  "topics": [
    {
      "id": "topic-foundations",
      "title": "Foundations",
      "chapter_anchors": ["1 Foundations"],
      "evidence": [
        {
          "kind": "lecture",
          "material_id": "slides-01",
          "locator": "Section 1"
        },
        {
          "kind": "exercise",
          "material_id": "exercise-01",
          "locator": "Task 2"
        }
      ]
    }
  ],
  "assessment_evidence": []
}
```

This is a complete valid contract for a course without past exams.

## Required fields

- `version`: currently `1`.
- `confirmed`: set to `true` only after comparing the manifest with the actual material inventory.
- `materials`: every source used by the guide, with a unique `id`.
- `topics`: every topic the guide must cover, with a unique `id`, at least one chapter anchor, and at least one evidence entry.
- `assessment_evidence`: optional; omit it or use an empty list when none exists.

Recommended material provenance values are `current-course`, `historical-same-course`, `same-examiner-other-course`, `related-course`, and `external`. Recommended formats include `text-pdf`, `scan`, `photo`, `docx`, `slides`, `web`, and `mixed`.

## Evidence kinds

Topic evidence may use:

- `official-scope`: syllabus, learning objective, module description, or official exam announcement;
- `lecture`: slides, script, assigned reading, or formula sheet;
- `exercise`: exercise, tutorial, lab, or worked solution;
- `sample-question`: official example or practice question outside a complete mock paper;
- `assessment`: official mock, sample exam, or past exam;
- `inference`: reasoned course-emphasis judgement, explicitly marked as inference.

Every evidence entry references a `material_id` and should give the finest verified `locator`. Do not invent a page number when only a file or section can be established.

## Optional assessment evidence

When a mock or past exam exists, add entries such as:

```json
{
  "id": "ws23-task-2a",
  "kind": "past-exam",
  "exam_id": "ws-2023-24",
  "material_id": "exam-ws23",
  "task": "2a",
  "marks": "8",
  "topics": ["topic-foundations"],
  "verbs": ["explain", "compare"],
  "wording_status": "verbatim"
}
```

`kind` may distinguish `official-mock`, `official-sample`, `past-exam`, and `historical-past-exam`. `marks` is optional when not printed or not reliably legible. `wording_status` may be `verbatim`, `reconstructed`, or `paraphrased`.

Assessment evidence must never be invented to make the contract look richer. An empty list is normal.

## Confirmation workflow

1. Inventory all published and supplied materials.
2. Build the topic list from their headings, learning objectives, and exercise structure.
3. Inspect scans and image-only pages visually.
4. Map each topic to at least one source and a planned guide chapter.
5. Add assessment evidence only for papers that actually exist and whose provenance is understood.
6. Review omissions, version conflicts, and excluded materials.
7. Set `confirmed` to `true`.

## Validation

Check the contract alone:

```text
python check_coverage.py --contract coverage.json
```

Check that every topic has a visible chapter anchor in the finished guide:

```text
python check_coverage.py --contract coverage.json --document guide.docx
```

Word and ODT documents are read through `office_text.py`, which must sit next to the checker. It reads the current view: text deleted under tracked changes, comments and field codes do not count as anchors, pending insertions do.

The checker validates IDs, evidence references, assessment references, confirmation state, and chapter-anchor presence. It cannot prove that a chapter is pedagogically sufficient or factually correct; source, number, and layout checks remain separate.
