# Tracked-Changes Redlining Playbook (.docx)

Battle-tested workflow for delivering surgical, fully reviewable edits in Word documents
by editing OOXML directly. Complements the general docx skill; read that first for
basics. Everything below was learned the hard way — skipping a step usually costs an
hour of debugging.

## 0. When to use which technique

| Task | Technique |
|---|---|
| Fix words/sentences inside a paragraph | §3 single-run tracked replace |
| Insert new sentences at a known spot | §3 with empty deletion (pure `<w:ins>`) |
| Rewrite/translate a whole paragraph | §4 paragraph replacement |
| Rewrite with italics/bold on some terms | §4 with multi-run insertion (§5) |
| Edit text you inserted earlier in this same round (not yet accepted) | plain string replace inside your own `<w:ins>` — it stays one clean insertion |
| Fix a hyperlink **target** | edit `word/_rels/document.xml.rels` — not trackable; tell the user |

## 1. Setup pipeline

```bash
mkdir docx_work && cd docx_work && cp <input>.docx base.docx
mkdir unpacked && cd unpacked && unzip -q ../base.docx
find . -type l -delete                # symlinks break re-zipping
# Optional: use a run-normalization tool only after verifying the safeguards below.
```

Then normalize `word/document.xml` (once, before any editing):
- Give every `<w:t>` the attribute `xml:space="preserve"` (`re.sub(r'<w:t>', '<w:t xml:space="preserve">', xml)`); otherwise leading/trailing spaces in split runs vanish.
- Remove all `<w:lastRenderedPageBreak/>` (stale layout hints that split runs).
- Merge adjacent text fragments only when this preserves their formatting and all
  field, hyperlink, revision, footnote and comment boundaries. Do not run a generic
  run merger unless its preservation behavior has been checked for this document.

Keep an untouched copy (e.g., `base.docx`) — the validator needs it as `--original`.

## 2. Core helpers (Python, regex on the raw XML string)

```python
RUN_RE = re.compile(r'<w:r(?:\s[^>]*)?>.*?</w:r>', re.DOTALL)

def run_parts(run):                       # -> (rPr_xml, text or None)
    rpr = re.search(r'<w:rPr>.*?</w:rPr>', run, re.DOTALL)
    t   = re.search(r'<w:t(?:\s[^>]*)?>(.*?)</w:t>', run, re.DOTALL)
    return (rpr.group(0) if rpr else ''), (t.group(1) if t else None)

def find_run_with(xml, needle):           # ALWAYS use this, never `needle in xml`
    for m in RUN_RE.finditer(xml):
        run = m.group(0)
        if '<w:delText' in run:           # skip already-deleted text  (GOTCHA #1)
            continue
        rpr, t = run_parts(run)
        if t and needle in t:
            return m, rpr, t
    return None, None, None
```

Every edit uses fresh, incrementing `w:id`s and a consistent editor label for that pass.
Set `w:author` to the actual assistant or an agreed label (for example, `Codex`, `Claude`
or `AI assistant`) and `w:date` to the actual edit time (ISO-8601 with Z). Preserve the
authors of existing revisions and pass the same new-editor label to validation.

## 3. Tracked replace inside one run

Split the matched run into: prefix run + `<w:del>` (old text as `<w:delText
xml:space="preserve">`) + `<w:ins>` (new text as normal run) + suffix run — all four
reusing the original run's `rPr` so formatting is preserved. For pure insertion, omit
the `<w:del>`; for pure deletion, omit the `<w:ins>`.

If the target phrase spans multiple runs, merge only adjacent plain-text runs with
identical `rPr` and no field, hyperlink, revision, footnote or comment boundary between
them. Otherwise perform a replacement that retains each original run's properties
and protected boundaries. If the available tool cannot do that safely, defer the
affected passage and explain the specific limitation; do not flatten it into one run.

## 4. Whole-paragraph replacement (rewrite/translate)

Use this technique when the authorized task changes the whole paragraph, such as a
full translation. For the Phase 5 language pass, edit at sentence level with §3 and
keep unchanged sentences in their original runs; do not replace a paragraph to change
one clause. Preserve non-text fields, footnote markers and comment anchors in either case.

1. Locate the paragraph via a **unique anchor string** that lies in an untouched run
   (`assert xml.count(anchor) == 1` before editing).
2. `s = xml.rfind('<w:p', 0, i)` … careful: match both `<w:p>` and `<w:p ` (see GOTCHA
   #4); `e = xml.find('</w:p>', i)`.
3. Wrap **every text run** in the paragraph in `<w:del>` (convert `<w:t>`→`<w:delText>`),
   skipping runs that already contain `delText` and non-text runs (comment references,
   bookmarks — leave them alone).
4. Insert one `<w:ins>` containing the replacement runs **immediately after `</w:pPr>`**
   (or after `<w:p…>` if no pPr), so the new text renders before the struck-out old text.
5. Reuse the first non-italic run's `rPr` as the base style for inserted runs.

**Verbatim re-inclusion:** when a paragraph you rewrite contains sentences that are
already good (e.g., your own accepted insertions from a previous round), re-include them
word-for-word if a full-paragraph replacement is actually necessary. Word will still
display them within the tracked replacement; this does not make them unmarked changes.
Prefer leaving those sentences in their existing runs during a sentence-level style pass.

## 5. Multi-run insertions (italics on defined terms)

Build the `<w:ins>` from segments `[(italic?, text), …]`. Italic rPr = base rPr with
`<w:i/><w:iCs/>` inserted **immediately after `<w:rFonts …/>`** — OOXML validates
element order inside `rPr`, so appending at the end can produce an invalid file
(GOTCHA #6). XML-escape `&` as `&amp;` in all inserted text; use typographic quotes
(“ ” ‘ ’) consistently with the document.

## 6. Rebuild, validate, verify (required goals for every round)

The commands below are one available toolchain, not a requirement to have a shell.
Check document integrity, the intended accepted text, visible revision scope and
author, and preservation of formatting, fields, links, comments and footnotes against
the baseline. Without a shell, use available native Word/DOCX tools to check the same
goals. Record any unavailable check specifically and do not describe the result as
fully validated. Without supported tracked changes, defer manuscript replacement;
an unmarked rewrite is not an alternative delivery route.

```bash
cd unpacked && zip -Xrq ../out.docx . && cd ..
python <docx-skill>/scripts/office/validate.py out.docx --original base.docx --author "<actual-editor-label>"
python <docx-skill>/scripts/accept_changes.py out.docx accepted.docx
pandoc -t plain --wrap=none accepted.docx -o accepted.txt     # --wrap=none! (GOTCHA #5)
```

Then grep `accepted.txt`:
- **Remnant scan:** source-language words, placeholder brackets, known-bad phrases —
  expect 0 (scope the word list per chapter so untouched chapters don't false-positive).
- **Presence scan:** distinctive new phrases — expect exactly 1 each.
- Optionally render a PDF (`soffice --convert-to pdf`) and eyeball one page per chapter.

Use the actual validator's reported checks as evidence; do not assume that invoking
it proves every goal above. Confirm that the document opens with available DOCX tools
and compare protected structures and the accepted view with the baseline. A text
export alone cannot prove field, formatting or comment preservation. Accept changes
only in a separate validation copy; keep the delivered document's revisions intact.

## 7. Gotcha list (each cost real debugging time)

1. **delText matching:** a naive text search matches text you already deleted; every
   finder/loop must skip runs containing `<w:delText`.
2. **`while needle in xml` loops forever** after the tracked replace, because the needle
   survives inside `<w:delText>`. Loop with `find_run_with` instead.
3. **Editing your own pending `<w:ins>`** = simple string replace on the ins content;
   do *not* nest ins/del. (Editing *foreign* or accepted text always gets ins/del.)
4. **After accepting changes with LibreOffice**, the XML is normalized: bare `<w:p>`
   without attributes, merged runs, renumbered ids. Anchors from the pre-accept file may
   not exist verbatim — re-derive anchors from the *new* base after every accept round.
5. **pandoc wraps lines at ~72 chars by default**, silently breaking phrase greps. Always
   `--wrap=none` for verification text.
6. **rPr element order matters** (`rFonts` → `i` → `iCs` → …); insert, don't append.
7. **Comments must survive:** never wrap `<w:commentRangeStart/End>` or comment-reference
   runs in `<w:del>`; keep supervisor comments anchored.
8. **Zotero/citation fields:** preserve field XML, instructions and relationships;
   never flatten citation fields into plain text for a language edit. Use a tool that
   supports the field structure or defer the affected passage. A warning about later
   re-linking does not substitute for preserving the original field.
9. **Symlinks inside the unpacked docx** (some generators create them) break `zip`;
   delete before repacking. Zip with `-X` from *inside* the unpacked dir.
10. **Unique anchors or nothing:** before each replacement, assert the anchor occurs
    exactly once; on failure, lengthen the anchor instead of hoping.

## 8. Iterative chapter workflow (long documents)

Round N: preserve the previous file, accept earlier changes only as authorized in a
working copy → that file is the new `base.docx` → apply chapter N's edits at the
granularity required by the task as fresh tracked changes → validate against the
new base → remnant/presence scans scoped to chapter N → deliver; supersede the previous
output file. This keeps each delivered document reviewable (one coherent change set)
instead of accumulating nested strike-throughs.
