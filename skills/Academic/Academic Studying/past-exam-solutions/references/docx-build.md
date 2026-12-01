# Building the solution document

## Approach

Write a Node script using the `docx` npm package (usually preinstalled — try `require('docx')` directly before reaching for `npm install`). `assets/docx_helpers.js` handles the formatting traps; `scripts/build_template.js` is a working build script with styles, numbering, header and footer already configured.

For a solution document, separate the **content** from the **rendering**. Content as plain data, one entry per block, and a small renderer that walks it:

```
build/
├── helpers.js     ← copy of assets/docx_helpers.js
├── content.js     ← the answers, as data
└── build.js       ← walks content.js, emits the .docx
```

This split pays off immediately, because solutions get revised. Fixing a number or rewording an answer is a one-line edit in `content.js` rather than surgery on interleaved formatting code, and a mistake there cannot break the layout.

```js
module.exports = [
  { h2: "WS 2023/24 · Task 4b — Collaborative filtering (15 marks)" },
  { question: "Calculate the expected performance of..." },
  { h3: "Model answer" },
  { p: "The mean is taken over **all** ratings the person gave." },
  { calc: ["mean(John) = (1 + 2 + 3) / 3 = 2.00",
           "mean(Fabian) = (2 + 2 + 1 + 2) / 4 = 1.75"] },
  { table: { head: ["Job", "r(J)", "r(F)"], rows: [["Associate", "1", "2"]], widths: [50, 25, 25] } },
  { pitfalls: ["The normalisation factor uses absolute values."] },
  { source: "Lecture 9, slide 31 (PDF p. 28). Shardanand & Maes (1995)." }
];
```

The renderer maps each key to a helper, and a small inline parser turns `**bold**` into runs so the content stays readable as prose.

Include the exam ID in every task heading. In a combined document it is what keeps a repeated `1a` unambiguous, and it is what `check_completeness.py` scopes against.

The build script takes its output path and content modules as arguments, so nothing is hard-coded:

```bash
node build.js /path/to/Solutions.docx content.js
```

Title, header and fonts come from the environment if you want to override the defaults: `DOCX_TITLE`, `DOCX_HEADER`, `DOCX_BODY_FONT`, `DOCX_MONO_FONT` (the older `EXAM_SOLUTION_*` names still work). Without them, title and header are the output file name.

`scripts/build_template.js` refuses an output that does not end in `.docx`, an output path that names one of its inputs, and an output that already exists. Pass `--overwrite` to rebuild your own earlier output after a fix; a solution document someone has annotated or edited since gets a new file name instead. Keep these checks when you adapt the template into your own `build.js`: the document is written to a temporary file and moved into place only when complete.

## Blocks specific to a solution document

The three recurring blocks map onto `callout()` — no new helpers needed, and the colours stay consistent with other documents built from these helpers:

| Block | Call | Why that kind |
|---|---|---|
| The question | `callout("Aufgabenstellung", lines, "exam")` | Blue reads as "this is from the paper" |
| Pitfalls | `callout("Fallstricke", lines, "warn")` | Orange is the warning colour throughout |
| Source | `callout("Kursreferenz", lines, "key")` | Distinct from both, and consistently the last block |

Use the labels of the document's own language. Where the question is not verbatim, say so in the callout title — `Aufgabenstellung (rekonstruiert)` — rather than in a footnote the reader will skip. Calculations go through `code()`; monospace preserves the alignment that makes a worked calculation readable.

## Helper reference

| Helper | Returns | Notes |
|---|---|---|
| `h1/h2/h3(text)` | Paragraph | Built-in heading levels, so a table of contents picks them up |
| `p(content, opts)` | Paragraph | Body text; `opts.size`, `opts.color`, `opts.align`, `opts.after` |
| `bullet(content, level)` | Paragraph | Bulleted list item, levels 0 and 1 |
| `numbered(content)` | Paragraph | Numbered list item; counters restart automatically per list |
| `code(lines, opts)` | **Array** | Monospace block, shaded, coloured left bar. Spread with `...` |
| `callout(title, lines, kind)` | **Array** | `kind`: `"exam"`, `"key"`, `"warn"`, `"tip"`. Spread with `...` |
| `table(headers, rows, widths)` | Table | `widths` are relative percentages, scaled to page width |
| `spacer(after)` | Paragraph | Add after a table — tables carry no bottom spacing |
| `pageBreak()` / `rule()` | Paragraph | Page break; horizontal rule |

## Traps the helper module already handles

Knowing why matters if you modify it.

**Tables need widths in two places** — `columnWidths` on the table and `width` on every cell, both `WidthType.DXA`. Percentages break in Google Docs.

**Table shading must use `ShadingType.CLEAR`.** `SOLID` renders black.

**Numbered lists continue across the document by default**, so the third list starts at 14. The module resets the counter whenever a non-numbered helper runs — which is why all content must go through the helpers. A raw `new Paragraph()` between two list items defeats it.

**Never put `\n` in a TextRun.** Separate paragraphs. `code()` handles this.

**Bullets need a numbering config, not a literal `•`.** The build template defines it.

**`PageBreak` must be wrapped in a `Paragraph`.** `pageBreak()` does it.

**Custom heading styles need `outlineLevel` set** or they never reach the table of contents. The build template sets it.

**Page size defaults to A4.** For US Letter: `page: { size: { width: 12240, height: 15840 } }`.

**Pagination keeps blocks together.** Headings carry `keepNext`; `code()` and `callout()` set `keepLines` and `keepNext`; table rows carry `cantSplit`. This is what stops a question box or a worked calculation being torn across a page boundary. Paragraphs you build by hand need these set yourself.

## Calculation blocks

Two things go wrong with worked calculations specifically.

**Width.** Monospace at size 18 half-points fits roughly 85 characters across A4 with normal margins. Longer lines wrap and destroy the alignment that made the block worth having. Check before building:

```js
content.filter(i => i.calc).forEach((i, n) =>
  i.calc.filter(l => l.length > 85)
        .forEach(l => console.log(`block ${n}: ${l.length} chars`, l)));
```

Restructure to a narrower layout rather than shrinking the font — a diagram nobody can read at 7pt has not been saved.

**Page splits.** A calculation broken across a page boundary is hard to follow, and a two-line orphan at the top of a page reads as a fragment. The helpers set `keepLines` on `code()` blocks; for anything you assemble by hand, set `cantSplit: true` on single-row table wrappers or keep blocks short enough to fit.

## Document invariants

Whatever creates the document, these have to hold:

- semantic Heading 1/2/3 styles and a coherent hierarchy;
- a table of contents;
- every task heading carrying its exam ID and label;
- question, pitfalls and source callouts distinguishable in text, not by colour alone;
- tables that fit the printable width, repeat their header rows, and do not split individual rows;
- calculations readable without shrinking the font;
- sensible page numbers, document language, and metadata;
- alternative text on meaningful diagrams;
- wording status visible wherever a question is not verbatim.

## Verification — do not skip

Render and look at it. Layout problems are invisible in code and obvious on the page:

```bash
# LibreOffice renders the DOCX to PDF (on Windows: soffice.exe, or its full path)
soffice --headless --convert-to pdf solution.docx --outdir .

pdftoppm -jpeg -r 75 solution.pdf page
ls page-*.jpg
```

If a docx skill with its own LibreOffice wrapper is installed, its wrapper may be used instead, called by its known path inside that skill. Never locate a script by searching the file system and running the first match.

Read the images. For an ordinary compendium, look at every page. For an unusually long one, build a contact sheet and additionally inspect every calculation, wide table, diagram and section boundary at readable resolution:

```bash
montage page-*.jpg -tile 6x -geometry 200x+2+2 contact.jpg
```

Check:

- A question box — border and fill intact on every line, no split across pages
- A page with a calculation block — no wrapping, alignment preserved
- A wide table — no column overflow, header repeated on the continuation page
- A numbered list — does it start at 1?
- No heading stranded at the bottom of a page
- The last page — is the document complete?

**This checks layout only.** It says nothing about whether the numbers are right. That is a separate pass — see `numeric-verification.md` — and skipping it is how a beautifully formatted document ships with a wrong answer in it.

If no rendering route exists at all, still check the structure and say so plainly: "The document was structurally checked but not visually rendered in this environment."

## If Node or `docx` is unavailable

Try these in order, and say which one you used:

1. `python-docx`, if installed;
2. LibreOffice/OpenOffice (`soffice`) driven from a generated `.fodt` or converted from Markdown;
3. Pandoc, `markdown → docx`;
4. Markdown as the delivered format, with the reason stated.

Do not claim a DOCX, a table of contents, or a visual check that the chosen route cannot actually produce.

## Common problems and their causes

| Symptom | Cause |
|---|---|
| Numbered lists count up across the document | Content bypassed the helpers, so the counter never reset |
| Table columns overflow the page | Widths don't sum correctly, or the scaling step was skipped |
| Calculation block wraps mid-line | Line longer than ~85 characters at size 18 |
| Callout border broken on some lines | Content added to the box without going through `callout()` |
| Callout or calculation torn across a page | The block bypassed `callout()`/`code()` and lost `keepLines` |
| Black table cells | `ShadingType.SOLID` instead of `CLEAR` |
| Table of contents empty | Headings not using built-in levels, or `outlineLevel` unset |
| Heading alone at the bottom of a page | Paragraph built by hand without `keepNext` |
