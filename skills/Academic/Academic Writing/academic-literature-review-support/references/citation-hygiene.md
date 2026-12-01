# Citation Hygiene & Source Verification

Practices for keeping a thesis's citations true and its text defensibly original.
Ordered by workflow: detect problems, resolve them, prevent plagiarism (§4 — the
highest-stakes section), then maintain the reference documents.

## 1. Verification workflow for any source

1. Search the exact title (+ first author). Prefer publisher pages, DOI resolvers,
   publisher-hosted PDFs, or the journal's site over aggregators.
2. Confirm: full author list, year, exact title, venue, volume(issue), pages/article
   number, DOI. Watch for preprint-vs-published divergence (arXiv/SSRN year and title
   may differ from the journal version).
3. Record access status precisely: `openly_licensed`, `free_to_read`,
   `institutionally_licensed`, `viewer_only`, `metadata_only`, `paywalled` or `unknown`.
   Visibility in one browser is only an observation; record the route and date.
4. Anything unconfirmed → keep, but mark: `note = {verify page range}` in BibTeX and a ⚠️
   marker in the overview doc. Never invent volume/pages/DOI to make an entry look done.
5. Classify the document type honestly: peer-reviewed article, conference paper,
   **editorial** (flag it — citing an editorial as if it were a study is a reviewer
   magnet), preprint/working paper (flag; suggest checking for a published version),
   standard, regulation, industry report.

### 1.1 Automated cross-index metadata triangulation

Use bibliographic APIs as a secondary identity check, not as a substitute for the DOI
landing page, publisher record, or the source text.

1. Normalize the DOI, resolve it, and inspect the DOI target or publisher record first.
   If the DOI belongs to a registration agency other than Crossref, use the appropriate
   agency metadata, DataCite when applicable, or the authoritative publisher record
   rather than treating a Crossref miss as an error.
2. For newly added or corrected references, attempt checks in two suitable available
   indexes, such as Crossref, OpenAlex, or Semantic Scholar. More lookups are optional;
   a match count is not a quality score. Sources without a DOI still require verification
   through an authoritative publication or proceedings record.
3. Compare normalized DOI, title, authors, publication dates and venue. Preserve real
   distinctions between online-first, issue and preprint versions; abbreviations,
   diacritics and author-order conventions are not automatically material conflicts.
4. Record one of four outcomes with the checked services and date:
   `confirmed` (identity supported and no material conflict), `discrepant` (a material
   field conflict remains), `unavailable` (the service could not be queried reliably), or
   `unresolvable` (the identifier or index coverage cannot establish the record).
5. Never convert `unavailable` or `unresolvable` into a negative match. Never overwrite
   project metadata from an API response automatically. Resolve material discrepancies
   against the DOI target, publisher, proceedings or another authoritative record and
   carry unresolved differences into the open-items list.
6. For repeated or batch checks, cache dated responses where the environment permits,
   respect service limits, use bounded retries, and report the denominator and failures.

This triangulation verifies bibliographic existence and identity only. It does not prove
peer review, full-text access, retraction status, study quality, inclusion eligibility,
or that the source supports a sentence in the thesis; those require their own evidence.

### 1.2 Verify the document and version separately

Bibliographic identity and file identity are separate checks. For every local or attached
full text, record its source, access date and version: Version of Record, accepted
manuscript, submitted manuscript/preprint, or unknown.

A file counts as the intended work only when its DOI, or a sufficiently strong combination
of title, authors and venue/year, matches the target record. A `.pdf` suffix, an
`application/pdf` response or a matching landing page is insufficient. Confirm that the
actual bytes open as a PDF. HTML returned when a PDF was requested, partial downloads,
login or landing pages, viewer wrappers and security pages stay outside the PDF cache. A
complete official publisher HTML full text may be recorded separately as
`publisher_html_fulltext`; it can support reading and citation, but it is not an acquired
PDF and must retain its URL, access date and representation type.

Prefer the Version of Record where it is legitimately available. An accepted manuscript
is usable when labelled as such; do not silently present it as the publisher version.
Keep quotations and page locators tied to the version actually read because pagination
and wording can differ. The operational parser, duplicate, cache and attachment checks
belong to `litreview-database-run`; this section governs source and version identity.

## 2. Secondary-citation artifacts: detection

Students often copy passages from a review paper's related-work section, importing that
paper's citations and even its wording. Red flags:

- **Numeric references in an author–year document.** "[16]", "[17]" inside a draft that
  otherwise uses (Author, Year) can indicate a different citation convention or an
  imported passage. Inspect the source and editing history; the marker alone does not
  establish copying or plagiarism.
- **Foreign voice.** First-person phrasing that cannot be the student's ("we felt",
  "our sample", "in our previous work") inside a background section.
- **Terminology drift.** The draft attributes a distinction or term to the primary
  source, but the wording matches a *secondary* rendering. Real example: a draft claimed
  Tolmeijer et al. distinguish "human-in-the-loop" vs. fully autonomous systems; the
  primary source actually distinguishes human-**in**-the-loop vs. human-**on**-the-loop,
  and the "autonomous intelligence" wording came from a different review. Always check
  the primary's own terms before letting an attribution stand.
- **Attribution shortcuts.** A framework credited to the paper the student read rather
  than to its originators (e.g., a governance-mechanisms triad credited to a recent
  paper when it originates from De Haes & Van Grembergen 2009; a levels taxonomy
  credited to one paper when it is that paper's *extension* of another's model). Ask:
  who first proposed this? Cite originator for the concept, the later paper for the
  extension/application — and say which is which in the text.
- **Broken fragments.** Sentences that stop mid-clause or mention artifacts of another
  document ("focused on a few of these levels but not on…") = paste damage.
- **Inaccessible links.** SharePoint/intranet URLs in a public thesis → replace with the
  public canonical source.

## 3. Secondary-citation artifacts: resolution

- **One fetch resolves many.** If several unresolved citations were copied from the same
  (open-access) review, fetch that review once and read its reference list — you get the
  full primary references, exact author lists, and often corrections to the student's
  paraphrase (e.g., a paper described as "child social care" whose actual title says
  "psychosocial care").
- Resolve to the primary source and cite it directly whenever the student can reasonably
  access it. Use "as cited in" only when the primary is genuinely unavailable.
- When the copied description and the primary source disagree, follow the primary and
  adjust the draft's wording.
- If even the resolved reference list truncates ("et al."), carry the uncertainty
  forward explicitly (note: confirm final author(s) against the published version).

## 4. Plagiarism prevention (highest-stakes section — read fully)

Citation errors get a comment. Plagiarism gets a procedure. Treat every sentence you
write into a student's document as something that must survive a Turnitin report *and* a
supervisor reading the source side by side. A real session produced exactly this failure:
a supervisor flagged the draft for plagiarism and citation problems, and part of the
cause was assistant-side — verbatim quotes carried over unverified, and paraphrases that
stayed too close to the source's sentence structure.

### 4.1 What actually counts as plagiarism here

Beyond copied text, all of these are reportable in a thesis:

- **Patchwriting** — keeping the source's sentence structure and swapping synonyms.
  This is the single most common assistant failure mode, because "polishing" a passage
  that was itself copied *preserves* the copy. Rewriting "AI systems are often unreadable,
  resulting in massive information asymmetries" into "AI systems are frequently opaque,
  producing substantial information asymmetries" is not a paraphrase — it is plagiarism
  with a thesaurus.
- **Translation without attribution** — translating a source's passage (EN→DE or DE→EN)
  is reproduction, not paraphrase. In multilingual theses this is a live risk: a German
  draft sentence may be a translated English source sentence, and translating it "back"
  during polishing can reconstruct the original almost verbatim.
- **Unmarked quotation** — correct citation but missing quotation marks. The citation
  proves you knew the source; the missing marks are what make it misconduct.
- **Structural plagiarism** — reproducing a source's argument sequence, section logic, or
  table of dimensions, even in new words, without saying whose structure it is.
- **Uncited common-source framing** — background paragraphs assembled from one review's
  related-work section (see §2, §3) are usually *both* secondary-citation artifacts and
  text-similarity hits.

### 4.2 Hard rules when writing into a student's document

1. **Never introduce a quotation you have not read in the source.** If the draft already
   contains an unverified quote, do not carry it forward silently into a rewrite. Either
   verify it, or, in an authorized content correction, replace it with an attributed
   paraphrase supported by material you have read and state why. Without that basis,
   defer the passage and record the missing verification; changing the quotation marks
   does not verify the claim. "It was already in the draft" is not a defence — a rewrite
   is a re-assertion.
2. **Paraphrase from the idea, not from the sentence.** Read the passage, state what it
   claims in your own structure (different order, different grammatical frame, different
   level of granularity), then attribute. If the result still tracks the original clause
   by clause, it is not finished.
3. **Prefer summary + attribution over close restatement.** Two sentences of "X argues
   that … , which they support with …" are safer and more scholarly than a full-length
   near-copy of the source's exposition.
4. **Quote deliberately and minimally.** Use verbatim wording only where the exact phrasing
   is the point (a definition being analysed, a contested term). Then: quotation marks +
   citation + page number, every time.
5. **Flag, don't launder.** When you encounter draft text that looks copied, say so in
   chat explicitly and mark it. Never quietly smooth it into fluent prose — that removes
   the evidence the student needs to fix the problem properly.
6. **Keep the seams visible during editing.** In tracked-changes work, if you replace a
   suspected copied passage, name the reason in the change summary ("replaced — appeared
   to be lifted from Batool et al.'s related-work section").

### 4.3 Pre-submission plagiarism self-audit

Run this before any milestone hand-in, and offer it proactively whenever a draft moves
toward submission. It is cheap and catches most of what supervisors catch.

1. **Inventory every quotation.** List each quoted passage with its citation and page.
   For each: is it verified against the source? does it have marks *and* page number?
   is quoting the right choice? Convert or verify anything that fails.
2. **Spot-check paraphrase distance.** For each paragraph that leans on one source, pull
   the source passage and compare structure, not just words. Ask: could a reader with
   both texts open say "this follows the original sentence by sentence"?
3. **Trace unattributed structure.** Any list, taxonomy, or dimension set in the draft:
   whose is it? Add "following X" / "adapted from X" where it belongs.
4. **Hunt foreign-voice and numeric-reference remnants** (§2) — these correlate strongly
   with text-similarity hits.
5. **Check substantial empirical, causal and ranking claims have an identifiable
   evidence anchor.** Own review results can point to the review's tables or extraction
   records; plainly identified reasoning and conventional signposting do not require
   invented external citations. Check that cited sources exist in the bibliography and
   reference documents, and classify uncited background entries rather than assuming
   every maintained candidate must be cited.
6. **Confirm quotation-style consistency** (straight vs. curly marks, ellipses as […],
   page-number format) — inconsistency is often the visible trace of pasted text.
7. **Recommend the student run their institution's similarity tool themselves** before
   submitting, and read the report rather than just the percentage. Note that you cannot
   run such a check: you can compare against sources you can fetch, but you have no access
   to the similarity corpus, so your audit is a complement to, not a substitute for, it.

### 4.4 If a supervisor has already raised plagiarism

- Respond to the person first: this is stressful, and the fix is procedural, not moral
  panic. Then get concrete.
- Ask what exactly was flagged — missing attributions, close paraphrase, secondary
  citations, or unmarked quotes — and target the audit at that, rather than sweeping.
- Name your own contribution honestly if your earlier edits were part of the cause. Do
  not over-apologize, and do not diffuse responsibility onto the student either.
- Then run §4.3 across the whole document, not only the flagged passages: the same habit
  usually recurs elsewhere.
- Advise the student to reply to the supervisor with what they changed and how they will
  prevent recurrence — supervisors respond well to a corrected version plus a process.

## 5. Statistics, claims, quotes

- **No naked numbers.** "90% of companies…" without a source: find a real, current,
  citable source for that claim or record the evidence gap. In an authorized content
  correction, change a number or remove a claim only with an explicit reason and
  verification. In a style-only pass, preserve the claim and flag it; do not substitute
  a different statistic or silently delete it. Keep the sampling unit and scope tied
  to the source rather than inferring them from the number.
- **Challenge suspicious claims** even in the student's own prose (e.g., "generative AI
  counts as strong AI" — false; correct it with a citable source). Content review beats
  polite silence.
- **Quotes:** reproduce only wording you have verified, with page number. Otherwise
  follow §4.2: an attributed paraphrase needs verified content, and a passage lacking
  that basis stays deferred with an open verification item. Keep quotation marks and
  citation styles consistent.
- **Definitions:** prefer canonical, peer-reviewed or standards sources for core terms
  (see litreview-methodology.md §6). National-language textbooks may stay as secondary
  co-citations or be dropped.

## 6. The living reference documents

Maintain the reference artifacts the project actually uses, within their declared
scope. Locate them through the handover document; preserve existing names and paths.
Reference maintenance does not itself authorize editing the student's Zotero/EndNote.

**A. Overview markdown** (`references_with_links.md` or similar)
- Header: purpose note ("working document, updated after substantive reference changes"), dated version line,
  status legend (e.g., ✅ verified · 📖 to read · 🔍 screening candidate · ⚠️ caution).
- Sections by role in the thesis, e.g.: 1. Theory basis (subsectioned), 2. Methodology,
  3. Screening candidates, 4. Own ideas / open questions.
- Per source: full citation (bold), link/DOI line with access status, and relevant
  **core ideas phrased for this thesis**, grounded in material actually read. Identify
  whether the evidence is metadata, abstract or full text. If only metadata is available,
  leave content notes pending rather than infer findings from the title.
- End: **open items list** — every unresolved verification, decision, or to-do. Update
  its status when the related work changes and preserve unresolved items between
  sessions; never let the list silently rot. If the overview has not been touched while
  the underlying literature moved on, say so instead of treating it as current.

**B. BibTeX file**, if maintained: keep matching records consistent with the overview
and the project's bibliography scope; use `note` fields for open verifications. Check
duplicate keys after batch additions. If no .bib is maintained, record that once in
the handover; create one only when requested or required by the agreed deliverable.

Where the project tracks them, keep bibliographic verification, provider access,
acquired-file status, file validation/version, reference-manager attachment, reading,
eligibility and coding in separate fields. "Full text available" must say whether it
means a visible provider page, a validated file, or a verified attachment with an
accessible backing file.

**Update rule:** when work adds a source to the working references or changes its
verified metadata, selection status, evidence-backed notes or unresolved items, update
the affected maintained artifacts and their dated change note. Mere mention, indexing
or a missing cross-match does not establish inclusion. Bibliographic verification is
not proof of full-text reading, screening or coding.

After substantive changes, finalize the handover, regenerate affected MAPs with the
project's existing updater, and inspect the delta. The overview is curated; MAPs are
generated inventories. Report unexecuted updates and stale exports explicitly. The
sequence and the access fallbacks are in SKILL.md, "Continuity across chats, projects
and platforms". When editing draft citations as plain text, flag citation-manager field
links that may need re-linking.
