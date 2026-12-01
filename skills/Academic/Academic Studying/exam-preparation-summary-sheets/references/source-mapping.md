# Mapping course content to reliable sources

The guide must distinguish current official course content, historical variants, exercises, assessment evidence, and supplementary material. This reference covers provenance, scans, extraction, and citation precision without assuming a specific PDF program or operating system.

## Inventory and provenance

For each source, record its title, role, version or term, and provenance:

- current official course material;
- historical material from the same course;
- material from the same examiner in another course or institution;
- related or external material;
- official solution, student notes, or third-party summary.

Do not treat these categories as equivalent. Current official content normally determines notation and scope. Historical or related material may explain a past question but does not automatically define the current course.

## Capability router

Choose the first reliable route that is already available:

| Available capability | Extraction action | Visual action |
|---|---|---|
| Host PDF/document tools | Batch-extract through the host API | Render or preview all pages through the host |
| `pdftotext` + `pdftoppm` | Use the recipes below | Rasterise pages with the recipe below |
| Python PDF library | Iterate pages and retain page separators | Use an installed renderer or direct page images |
| Office/PDF desktop application | Export or copy text page by page | Use page thumbnails plus full-page inspection |
| None of the above | Record extraction as unavailable | Inspect supplied pages directly and report the limit |

Do not stop at “use the strongest route”. Once a row is selected, execute a repeatable extraction and page-mapping procedure and retain its outputs until the guide is verified.

## Batch text extraction recipes

When `pdftotext` is available, preserve the source folder structure so same-named files do not overwrite each other.

PowerShell:

```powershell
$materialRoot = (Resolve-Path -LiteralPath '.\materials').Path
$textRoot = Join-Path (Get-Location) 'extracted-text'
Get-ChildItem -LiteralPath $materialRoot -Filter '*.pdf' -File -Recurse | ForEach-Object {
    $relative = [IO.Path]::GetRelativePath($materialRoot, $_.FullName)
    $target = Join-Path $textRoot ([IO.Path]::ChangeExtension($relative, '.txt'))
    New-Item -ItemType Directory -Path (Split-Path -Parent $target) -Force | Out-Null
    & pdftotext -layout $_.FullName $target
    if ($LASTEXITCODE -ne 0) { throw "pdftotext failed: $($_.FullName)" }
}
```

Bash or zsh:

```bash
material_root="$(cd materials && pwd)"
text_root="$PWD/extracted-text"
find "$material_root" -type f -iname '*.pdf' -print0 |
while IFS= read -r -d '' pdf; do
  relative="${pdf#"$material_root"/}"
  target="$text_root/${relative%.*}.txt"
  mkdir -p "$(dirname "$target")"
  pdftotext -layout "$pdf" "$target" || exit 1
done
```

If the selected shell cannot safely handle the filenames, use its native file API or an installed PDF library instead of rewriting paths as unquoted text.

Batch-extract candidate materials when practical and search for the exact terminology the course uses. Record pages where extraction is sparse, scrambled, or absent.

Sparse text on a slide that should contain a model, process, table, or worked example usually means image-only content. Render and inspect it rather than concluding that the content is unavailable.

## PDF-page mapping and rendering recipe

PDF page numbers, printed slide numbers, and document page labels are separate locators. Preserve all that can be verified in a mapping table:

```text
material_id | pdf_page | printed_locator | rendered_file | extraction_status
```

For one suspicious or important PDF when Poppler tools are available:

```bash
mkdir -p rendered-pages
pdfinfo source.pdf
pdftoppm -jpeg -r 120 source.pdf rendered-pages/page
pdftotext -f 7 -l 7 -layout source.pdf -
```

`pdftoppm` names images from PDF page order; record the emitted filename rather than assuming zero-padding. The last command isolates PDF page 7 so its extracted text can be reconciled with the seventh rendered image and any printed slide number. Repeat this check at the beginning, after section breaks or inserted cover pages, and at the end before claiming a constant slide/PDF offset.

On PowerShell the same executables can be called without changing the logic:

```powershell
$pdf = (Resolve-Path -LiteralPath '.\source.pdf').Path
$pageRoot = Join-Path (Get-Location) 'rendered-pages\page'
New-Item -ItemType Directory -Path (Split-Path -Parent $pageRoot) -Force | Out-Null
& pdfinfo $pdf
& pdftoppm -jpeg -r 120 $pdf $pageRoot
& pdftotext -f 7 -l 7 -layout $pdf '-'
```

When Poppler is unavailable, reproduce the same mapping with the host renderer, a PDF library, or manual thumbnails. The invariant is the mapping, not the command name.

## Scans, photographs, and handwriting

For scans or photographs, separate:

- printed course content;
- scan artefacts, stamps, and page furniture;
- highlighting and marginalia;
- handwritten candidate or student work;
- official annotations whose provenance is established.

Handwritten student work is not authoritative merely because it appears next to a printed task. Use it only when the user asks for its assessment or an official source confirms it.

When assessment wording is used as evidence, label it `verbatim`, `reconstructed`, or `paraphrased`. Never let handwriting silently complete an illegible printed value.

## Source precedence

Use this default hierarchy, adjusted when the course context explicitly requires otherwise:

1. current official scope statements, learning objectives, and course materials;
2. current official exercises, solutions, samples, and mock exams;
3. official past exams and historical materials from the same course;
4. material from the same examiner elsewhere;
5. reputable external sources, clearly labelled as additions.

For an old exam question, an official old solution may explain historical marking while current materials remain authoritative for what a learner should reproduce now. State material differences.

## Citation precision

Use the finest location actually verified:

- printed slide plus PDF page;
- exercise sheet, task, and page;
- chapter and section;
- file and topic when pagination cannot be established reliably.

Slide numbers and PDF pages may differ, and the offset may change within a deck. Do not assume a constant offset without checking it. A coarse correct reference is better than a fabricated exact one.

Spend the extra effort to reach page-level precision for key definitions, formulas, and disputed conventions when the source permits it.

## Duplicate and conflicting materials

File names and folder numbers are not authoritative. Compare content, versions, dates, or hashes with whatever tools are available.

Hash duplicates before analysing a large material set. This detects byte-identical copies; near-duplicates still require title, page-count, and content comparison.

PowerShell:

```powershell
$materialRoot = (Resolve-Path -LiteralPath '.\materials').Path
Get-ChildItem -LiteralPath $materialRoot -File -Recurse |
  Get-FileHash -Algorithm SHA256 |
  Group-Object Hash |
  Where-Object Count -gt 1 |
  ForEach-Object { $_.Group | Select-Object Hash, Path }
```

Bash/zsh with `sha256sum` and `awk`:

```bash
find materials -type f -print0 |
  xargs -0 sha256sum |
  sort |
  awk 'NR==1 { h=$1; first=$0; n=1; next }
       $1==h { if (n==1) print first; print; n++; next }
              { h=$1; first=$0; n=1 }'
```

On systems with GNU `uniq`, `sort | uniq -w 64 -D` is a shorter equivalent after `sha256sum`. Do not delete duplicates automatically: record which canonical copy is used and why, because folder placement may carry semester or provenance information.

When sources disagree:

1. name the conflicting files and statements;
2. determine which is current and which has higher authority;
3. use the supported reading as primary;
4. show a material alternative when a learner could reasonably encounter it;
5. record the conflict in the coverage contract and final report.

Do not silently repair an inconsistent example. The learner needs to understand why the guide differs from the page they may later review.
