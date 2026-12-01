# Completeness contracts

A completeness contract is a small, confirmed manifest of every task that must appear in the solution. It is authoritative because it has been visually checked against the paper. Text extraction and regular expressions may help create it, but they do not establish completeness on their own.

## Contract format

Use JSON so the checker can run with only a standard Python interpreter:

```json
{
  "version": 1,
  "confirmed": true,
  "exams": [
    {
      "id": "ws-2023-24",
      "title": "Past exam WS 2023/24",
      "source": "past-exam-ws23-24.pdf",
      "anchors": ["Past exam WS 2023/24", "WS 2023/24"],
      "question_status": "reconstructed",
      "tasks": [
        {"label": "1a", "marks": "2", "title": "Project planning components"},
        {"label": "1b", "marks": "3", "title": "Magic triangle"}
      ]
    }
  ]
}
```

Required fields are `version`, top-level `confirmed`, `exams`, each exam's stable `id`, and each task's `label`. `title`, `source`, `anchors`, `marks`, and task `title` are strongly recommended.

`anchors` are phrases that identify the exam's section in a combined solution. For a multi-exam contract, every exam needs at least one anchor that appears in its section heading. For a single-exam solution, the checker can use the whole document if no anchor is supplied.

`question_status` may be `verbatim`, `reconstructed`, `paraphrased`, or `mixed`. Task-level status may override the exam-level value when needed.

## Creating the contract

If the source has usable text, seed a draft:

```text
python check_completeness.py --exam paper.pdf --write-contract contract.json
```

The script tries available Python PDF readers and then an available `pdftotext` command. It also accepts `.txt`, `.md`, `.docx`, and `.odt`; Word and ODT files are read through `office_text.py` (keep it next to the checker) in their current view, so text deleted under tracked changes, comments and field codes do not count and pending insertions do. A scan with no embedded text will usually produce an empty or incomplete draft.

`--write-contract` never replaces a file silently. It refuses a target that is one of its input files, and it refuses an existing contract, because that may be one you already corrected and confirmed. Choose a new file name, or pass `--overwrite` when you really mean to replace a draft. The new contract is written to a temporary file and moved into place only when complete.

Open the paper visually and correct the draft. Add missed tasks, marks, tables, diagrams, and stable section anchors. Set top-level `confirmed` to `true` only after this comparison. For several papers, combine their exam entries into one contract and keep IDs unique.

## Verifying the solution

```text
python check_completeness.py --contract contract.json --solution solutions.docx
```

The checker refuses to treat an unconfirmed contract as proof. `--allow-unconfirmed` exists only for diagnosis while drafting.

The solution should use visible task headings such as `1a`, `1a)`, `Task 1a`, or `Aufgabe 1a`. In a combined document, use a clear exam heading matching one of the contract's anchors. The checker scopes repeated labels such as `1a` to that exam section.

The checker answers only whether the expected labels appear in the correct sections. It does not prove that the answers are correct, substantive, or based on the right question. Keep the numerical, source, and layout checks separate.

## When automation cannot seed the contract

Create the JSON manually from visual inspection. This is the expected route for photographs, handwritten papers, unusual numbering, or poor OCR. Do not force a misleading parser result into an authoritative role.
