---
name: source-claim-check
description: "Check a cited text against its sources: each claim against the source it cites, direct quotations against the page, numbers and secondary citations, plus paraphrase distance through a word-sequence scan against the source PDFs (runs of six or more identical words, striking five-word runs, tables included). Built on an independent checking brief and an agreed depth: full, parallel, targeted or off, with a skipped check labelled unchecked. Use for source, citation or plagiarism checks, before submitting or passing on a cited text, after criticism of the citations, and when someone asks to check the references, to run a claim-to-source check, or to speed up or skip the source check."
license: MIT
metadata:
  version: "1.1.2"
---

# Source Claim Check

A check is there to find errors, not to produce agreement. The checker does not know how
the text came about and gets no assurance that anything is already correct. A finding
counts only with its location. Check against the source text itself, never against memory,
an abstract or a summary. Where the text is missing, the claim is "not checkable".

Reports and findings are written in the language the user and the conversation use, unless
the user or the project sets another; quotations stay in their original language.

## 1. Agree the depth (once, at the start)

| Depth | Content check | Mechanical (always, except with "off") |
|---|---|---|
| **full** | every sentence, independent checker | word sequences, quotations, risk sentences |
| **parallel** | every sentence, sections split across several checkers; faster with the same coverage | same |
| **targeted** | only risk sentences (quotations, numbers, strong claims) and flagged word sequences; the rest "not checked for content" | same |
| **off** | nothing; the text counts as "source check: unchecked" | nothing |

- If the brief or the project file states the depth, it applies without asking.
- Otherwise ask once and recommend: **full** before submission, before passing the text on
  to supervisors or clients, and after an allegation of plagiarism or faulty citation. For
  working drafts **parallel** where subagents are available, otherwise **targeted**.
- The chosen depth appears in the report, in the delivery and in the project handover. An
  unchecked text is never passed on silently as if it had been checked.

## 2. Provide the material

1. **Draft with stable identifiers:** a .docx directly (`overlap.py` numbers paragraphs
   `P<n>` the same way as the `dump` of word-redline, table cells `T<t>.R<r>.C<c>/P<n>`) or
   .md/.txt with blank lines between paragraphs.
2. **Sources as files:** the cited works as PDF or text, for example Zotero attachments or
   project folders. If `corpus.py` reports "needs OCR", the file has no text layer. Then
   arrange OCR or list the affected claims as "not checkable".
3. **Citation → source mapping:** a table short citation → corpus id (`corpus.py list`
   helps). Check the same author in the same year (2022a/2022b) and name variants
   separately, because that is where mix-ups happen.
4. **Build the corpus:** `python3 corpus.py build corpus/ sources/*.pdf`. The page label
   reads "p. X (PDF p. Y)" when the printed page was detected consistently, otherwise
   "PDF p. Y". For direct quotations the printed page counts; when in doubt, confirm it on
   the page image. Files with the same name from different folders get an id with a short
   hash (`name__3f2a1c`). Names that differ only in case use the same rule, so a corpus
   can move between filesystems. When an older index maps two IDs to one page file, build
   a new, empty corpus from **all original sources** listed in its index. Run `list`,
   check a page from each affected source and update the citation-to-ID mapping.

The tools are in the skill folder under `scripts/` (`corpus.py`, `overlap.py`); call them
with their full path or copy both scripts together into the working folder. Requirements: Python 3 with
`pypdf`, plus `lxml` for .docx.

## 3. Mechanical scans

`python3 overlap.py draft.docx corpus/ --five --risk --out word-sequences.md`

- **unquoted** (6 or more identical words): the passage must either be rewritten from the
  idea or marked as a quotation with quotation marks and page. A citation alone is not
  enough.
- **quoted:** check the wording character by character and the page reference.
- **striking 5-word:** look at each one. Technical terms, proper names, titles and fixed
  phrases are not findings; borrowed wording is.
- **Tables** are included. Borrowed wording shows up there just the same.
- **Risk sentences** (`--risk`): sentences with a quotation, a number or a strong claim.
  They are the mandatory scope of the "targeted" depth.
- **Limits:** the scan does not find translated borrowings (for example German↔English),
  borrowed outlines or sequences of argument. That is what the content check is for. The
  similarity check of a university or publisher uses a different comparison corpus;
  recommend that the user runs it and reads the report, not just the percentage.

## 4. Content check

Checking brief, passed verbatim to a subagent or to your own separate checking pass
(replace the placeholders):

```text
Role: independent checker. Find errors, do not confirm. You do not know how the text came
about and must not reconstruct it. An author's assurance that something has been checked
is not evidence.
Mode: claim against source for <text, chapter, purpose>. Also paraphrase distance and
consistency with <other chapters / figure>.
Material: draft <path> (paragraphs with identifier [P..]); page texts via
`python3 corpus.py find|page|grep <corpus> ...` (output "p. X (PDF p. Y)": p. = printed
page, authoritative for direct quotations; text extraction can contain hyphenation
artefacts); citation → source mapping <path>; word-sequence report <path>. For <sources
without text> there is no page text: list the claims resting on them as "not checkable".
Scope: every sentence of paragraphs <range>. No sampling, no frequency estimates.
Check:
1. Does the cited source carry the sentence? Scope (single case or general), modality
   (found / argue / expect), attribution (authors, respondents, third-party work cited by
   the authors), numbers with their base, setting, causation or association. Report
   secondary citations.
2. Direct quotations: wording character by character and the printed page.
3. Paraphrase distance: does a sentence follow the source clause by clause, or take over
   longer word sequences without quotation marks?
4. Internal consistency: references to chapters, tables and figures; the same terms and
   group names as at the point of reference; contradictions with other chapters.
5. Unsupported substantive claims (empirical, causal, comparative) without a citation and
   without being marked as the author's own reading.
Evidence rule: every finding with source, page and a short verbatim excerpt (at most
15 words, enough to find it again). Findings without evidence are discarded.
Output (<language>, no summary, no praise), file <path>/report_<part>.md:
1. Wrong or to be corrected: paragraph, part of the sentence (one line), problem, evidence,
   severity (high / medium / low), correction proposal in your own words.
2. Confirmed: checked claims that the source carries, with location.
3. Missing: claims without a citation.
4. Internal contradictions.
5. Where an outsider would get stuck: unclear terms, jumps, references.
```

- **full:** one checker for all sentences; for long texts several, one after the other.
- **parallel:** split the draft by sections and give all checkers the same brief, each with
  its own range. Start them all at once; each delivers one file. A good axis for the split:
  chapters or sections. A bad one: spreading the same checking rule across several
  checkers, because that produces inconsistent standards.
- **targeted:** the brief covers only the risk sentences and the flagged word sequences;
  the rest is listed as "not checked for content".
- **Without subagents:** after writing, run a separate falsification pass and read the
  draft as if someone else had written it. The report then says "not checked
  independently".

## 5. Merge and decide

- Re-read every finding of severity high or medium at its location yourself, because
  checkers err too. Then confirm, weaken or discard it, each with a reason.
- Give the user a findings table: location · problem · evidence · severity · proposal. The
  user decides about changes to the content. Corrections in a Word file go in as tracked
  changes: through word-redline where it is installed, otherwise with the available docx
  tooling, or as a corrected copy with a change list if that tooling cannot track changes.
- Take nothing from a checker's report into the text unchecked. Mark suspicious passages
  instead of smoothing them over silently; otherwise the pointer the user needs for the fix
  disappears.
- Save the report, for example as `source-check_<topic>_<YYYY-MM-DD>.md`. It contains the
  depth, the scope, the sources with their status (checked / not checkable), the findings,
  the scan results and open points.

## 6. Standard for citations

- **Direct quotation:** wording character by character, omissions as […], emphasis marked,
  quotation marks and page reference according to the citation style in force. A quotation
  that nobody has read in the original is not adopted; it is checked or reported as open.
- **Paraphrase:** written from the idea and in its own structure. Swapping synonyms within
  the same sentence structure is patchwriting, even with a citation. A translation is not a
  paraphrase.
- **Scope and modality** of the source are kept. Numbers keep their base, and sample and
  setting are not generalised.
- **Borrowed outlines**, taxonomies and dimensions carry "following X" or "adapted from X".
- **Secondary citations** are recognisable as such, or the original is checked.
