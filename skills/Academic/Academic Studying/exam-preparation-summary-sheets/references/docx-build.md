# Capability-based document creation and verification

The required outcome is a readable, editable, verifiable study guide. No single office suite, AI host, shell, runtime, or document library is mandatory.

## Choose an available creation route

Inspect the environment and use the strongest safe route already available:

1. a native document-generation capability supplied by the current platform;
2. Microsoft Word automation when Word is installed and application automation is permitted;
3. LibreOffice or OpenOffice, including `soffice`, when available;
4. an installed library such as `python-docx` or the Node `docx` package;
5. Pandoc or another existing converter;
6. Markdown as a transparent fallback when no reliable office-document route exists.

Do not install a package, launch a desktop application, or use an external conversion service without the permission required in the environment. Do not claim DOCX or visual verification if the available route cannot provide it.

`assets/docx_helpers.js` and `scripts/build_template.js` are optional for environments that already provide Node and the `docx` package.

## Route recipes

After capability detection, choose one route and follow its concrete recipe:

| Route | Build | Verify |
|---|---|---|
| Word or native office API | Create semantic headings, lists, tables, header/footer, and save as DOCX | Export to PDF, inspect all pages, then run the structural checks below |
| LibreOffice/OpenOffice | Create in Writer or open a generated DOCX/ODT | Convert headlessly with `soffice`, then inspect PDF pages |
| Node `docx` | Use the supplied helper and assembler recipe below | Syntax-check, build, inspect OOXML, convert through an available office renderer |
| `python-docx` | Build with explicit styles and section properties | Inspect OOXML and convert through an available office renderer |
| Pandoc | `pandoc guide.md --toc --number-sections -o guide.docx` | Open/export or convert the DOCX, then inspect pages |
| Markdown fallback | Deliver the structured Markdown and its coverage check | Preview the rendered Markdown and disclose that office layout was not tested |

These are branches, not cumulative requirements. A platform need not provide every route.

## Keep content separate from rendering

For a long guide, split content by chapter or store it as structured data, then render it. This keeps factual and numerical corrections separate from layout logic.

A useful content record includes:

```text
topic_id, chapter, section_type, content,
evidence_class, source, locator, confidence
```

Use platform-neutral path handling. Accept the output path as an argument or derive it inside the authorised workspace. Never hard-code `/mnt/...`, drive letters, home directories, or product-specific output folders.

## Document invariants

Whatever tool creates the document, preserve these invariants:

- semantic Heading 1/2/3 styles and a coherent hierarchy;
- a table of contents when the format supports it;
- evidence callouts state their class and source rather than using colour alone;
- tables fit the printable width, repeat header rows, and avoid splitting individual rows;
- headings stay with following content where possible;
- calculation and code lines remain readable without tiny fonts or misleading wraps;
- page numbers, language, and metadata are sensible;
- meaningful images and diagrams have alternative text when supported;
- the provenance section states whether past-exam evidence was available.

The optional JavaScript helper handles widths, shading, list instances, repeated headers, non-splitting rows, and heading continuity. Adapt fonts and page size to the actual document.

## Long-document strategy

Keep chapter sources modular. Rebuilding a 60-page guide after a one-line correction should not require editing a monolithic formatting script. Use stable topic IDs from the coverage contract so chapter reorganisation does not break traceability.

For a running example, store the scenario and its source once, then reference it consistently. Do not duplicate divergent copies across modules.

## Render using what exists

Visual verification needs a rendered representation. Use one available route:

- export to PDF from Word;
- convert with LibreOffice/OpenOffice;
- use the host platform's renderer or preview service;
- use another installed office-compatible converter.

Then preview or rasterise the pages with an available PDF or image tool. Capability detection matters more than a fixed command.

### Executable LibreOffice + Poppler recipe

Use this branch when `soffice`, `pdfinfo`, `pdftoppm`, and `pdftotext` are available. The commands are ordinary executable calls; use the quoting syntax of the active shell.

PowerShell:

```powershell
$document = (Resolve-Path -LiteralPath '.\guide.docx').Path
$renderDir = Join-Path (Get-Location) 'rendered-guide'
New-Item -ItemType Directory -Path $renderDir -Force | Out-Null
& soffice --headless --convert-to pdf --outdir $renderDir $document
if ($LASTEXITCODE -ne 0) { throw 'DOCX-to-PDF conversion failed' }
$pdf = Join-Path $renderDir ([IO.Path]::GetFileNameWithoutExtension($document) + '.pdf')
& pdfinfo $pdf
& pdftoppm -jpeg -r 120 $pdf (Join-Path $renderDir 'page')
& pdftotext -layout $pdf (Join-Path $renderDir 'guide.txt')
```

Bash or zsh:

```bash
document="$PWD/guide.docx"
render_dir="$PWD/rendered-guide"
mkdir -p "$render_dir"
soffice --headless --convert-to pdf --outdir "$render_dir" "$document" || exit 1
pdf="$render_dir/guide.pdf"
pdfinfo "$pdf"
pdftoppm -jpeg -r 120 "$pdf" "$render_dir/page"
pdftotext -layout "$pdf" "$render_dir/guide.txt"
```

Confirm that the PDF exists and that the page images span page 1 through the page count reported by `pdfinfo`. Search `guide.txt` for chapter headings, numbered-list starts, the playbook, pitfalls, and provenance. Text extraction is a fast diagnostic; it does not replace looking at the page images.

If the environment exposes a wrapper around LibreOffice rather than `soffice` directly, pass the same input, output directory, and headless-conversion intent through that wrapper. Do not copy a hard-coded wrapper path from another platform.

If no rendering route is available, still inspect the document structure and report: “The document was structurally checked but not visually rendered in this environment.” Do not silently downgrade the check.

## Visual and structural QA

Inspect every page for an ordinary guide. For an unusually long document, inspect a contact sheet containing every page and inspect all calculation pages, wide tables, diagrams, continuation pages, and section boundaries at readable resolution.

Check:

- title page, contents, and chapter order;
- no clipped, overlapping, missing, or substituted text;
- no calculation or diagram wraps misleadingly;
- continuation tables repeat headers and keep rows intact;
- headings are not stranded at page bottoms;
- evidence, key-point, warning, and tip callouts remain distinguishable without relying only on colour;
- numbered procedures restart correctly;
- the playbook, pitfalls, and provenance sections are present;
- no unintended blank page or excessive gap hides omitted content.

Run any available heading, accessibility, package-integrity, or document-structure audits in addition to visual inspection. These checks do not validate calculations or evidence claims.

## Optional Node template

When Node and `docx` are available:

```text
node build_template.js output.docx part1.js part2.js
```

The template accepts a platform-appropriate output path and chapter modules. If `require('docx')` fails, select another creation route or configure the already-installed module path according to the host environment. Do not assume a package is globally resolvable.

The output path must end in `.docx` and must not name one of the input files. An existing output is not replaced unless you pass `--overwrite`, which is meant for rebuilding your own earlier output; a guide someone has edited since gets a new file name instead. The document is written to a temporary file next to the target and moved into place only when it is complete. Title, header, creator, description and body font can be set through `DOCX_TITLE`, `DOCX_HEADER`, `DOCX_CREATOR`, `DOCX_DESCRIPTION` and `DOCX_BODY_FONT`, the monospace font of the helpers through `DOCX_MONO_FONT`; the older `CHEATSHEET_*` names still work. Without them, title and header are the output file name.

### Modular build layout

For a long guide, keep the tested helper separate from content modules:

```text
build/
|-- helpers.js       copy of assets/docx_helpers.js
|-- part1.js         front matter and first chapters
|-- part2.js         next chapter group
|-- calculations.js verified numerical artifacts or imports
`-- output.docx
```

Each part exports an array or a function returning an array:

```js
const H = require('./helpers');

module.exports = function part1() {
  return [
    H.h1('1 Foundations'),
    H.p('Explain the idea before the lookup table.'),
    ...H.code(['input = 12', 'result = input / 3']),
    ...H.callout('Practised', ['Exercise 2, task 1'], 'exam'),
    H.table(
      ['Step', 'Purpose'],
      [['1', 'Identify the givens'], ['2', 'Apply the course convention']],
      [25, 75]
    ),
    H.spacer(),
  ];
};
```

Build it with:

```text
node build_template.js output.docx part1.js part2.js
```

After a content fix, rebuild the same output with `node build_template.js --overwrite output.docx part1.js part2.js`.

Syntax-check the assembler, helper, and each part before building:

```text
node --check build_template.js
node --check helpers.js
node --check part1.js
```

### Helper API

| Helper | Returns | Operational note |
|---|---|---|
| `h1/h2/h3(text)` | Paragraph | Semantic heading with `keepNext`; built-in level feeds the table of contents |
| `p(content, opts)` | Paragraph | Plain string or rich runs `{t,b,i,mono,color}` |
| `bullet(content, level)` | Paragraph | Bullet levels 0 and 1 |
| `numbered(content, level)` | Paragraph | New separated procedure restarts at 1 |
| `code(lines, opts)` | Array | Spread with `...`; one paragraph per line, kept together where possible |
| `callout(title, lines, kind)` | Array | Spread with `...`; `kind` is `exam`, `key`, `warn`, or `tip` |
| `table(headers, rows, widths, opts)` | Table | Widths are relative and scaled to printable width; header repeats; rows do not split |
| `spacer(after)` | Paragraph | Adds reliable space after a table |
| `pageBreak()` / `rule()` | Paragraph | Wrapped page break or horizontal rule |

### DOCX traps the helper handles

- **Table widths exist twice.** Set both `columnWidths` on the table and `width` on every cell using `WidthType.DXA`; scaled widths must sum to the printable table width.
- **Use `ShadingType.CLEAR`, not `SOLID`.** `SOLID` can render as black cells in office applications.
- **List instances are explicit.** Otherwise separate numbered procedures continue from the previous number. Route intervening content through helpers so the boundary is registered.
- **Do not put `\n` in a `TextRun`.** Use separate paragraphs; `code()` splits lines safely.
- **Bullets use a numbering configuration.** A literal bullet glyph does not behave like a semantic list.
- **Wrap `PageBreak` in a paragraph.** The helper does so.
- **Headings need built-in heading levels or `outlineLevel`.** Visual styling alone does not populate the table of contents.
- **Callout paragraphs need coordinated borders and keep rules.** The first line owns the top border, the last owns the bottom border, and internal lines must not strand the title.
- **Rows need `cantSplit`; headers need `tableHeader`.** These are separate from keeping paragraphs together.

### Symptom-to-cause checks

| Symptom | Likely cause or check |
|---|---|
| Numbered lists continue at 14 | Content bypassed the helper or no new list instance was allocated |
| Table overflows the page | Widths were not scaled to printable DXA width or cell widths disagree |
| Table cells render black | `ShadingType.SOLID` was used instead of `CLEAR` |
| Table of contents is empty | Headings lack semantic levels or `outlineLevel` |
| Diagram or formula wraps | Line is too wide, font too large, or block uses proportional text |
| Callout border breaks | Top/bottom border assignment or `keepNext`/`keepLines` is inconsistent |
| Heading is alone at page bottom | `keepNext` missing or the following block is itself too large |
| Table header does not repeat | `tableHeader: true` missing on the first row |

### OOXML spot-check when no office renderer exists

A DOCX is a ZIP package. With an available ZIP reader, inspect `word/document.xml` and confirm that it contains heading paragraphs, `w:tblHeader` for repeated headers, and `w:cantSplit` for rows. This proves that the requested structure was written, not that an office application renders it well. State the limitation explicitly.
