# Manuscript sources in a Zotero collection

## Inventory from the saved version

Secure a dated working basis with path, hash, size and revision view. Inventory the DOCX parts that actually exist; include text boxes and hyperlink targets if present. Word field instructions and visible text are two separate tracks. Field boundaries can run across several paragraphs. Do not treat the bibliography as normal main text; do not only search for `(Author, Year)`, but also read narrative citations, corporate authors, standards, web links and written-out source names.

Minimal mapping record per occurrence:

`occurrence_id, document_sha256, part, paragraph_or_cell, exact_text, revision_state,
scope, citation_form, candidate_items, resolved_item_uri, work_identity_evidence,
claim_support_status, decision, open_issue`

Paragraph numbers need a convention (for example a zero-based XML index), the part path and the hash. They are not manuscript pages. Show the passage with its context so that another checker can verify the mapping. Several labels can mean the same work; one author-year label can mean different works. Count these separately.

## Identity and duplicates

1. Determine the library and the target hierarchy as they are now. Look for the existing collection before you create it. A folder of the same name in another library or under another parent is not automatically the target.
2. Read the relevant holdings for the duplicate check. For a large library, page through the results and save UTF-8 snapshots. For the local API, verify pagination support and the returned records. Record any truncation or timeout as a gap.
3. Use existing field URIs as a strong identity trace, then DOI/arXiv/ISBN/URL, verified title, authors, outlet, date and publication version. Check DOI collisions between Zotero keys as record duplicates. Do not automatically equate a preprint with the journal version, or method texts of the same name in different outlets.
4. For several works by the same author, map each passage concerned. Check the original passages if the context or the bibliography does not settle the identity. Report open cases with candidates and a reason; do not invent a new title.
5. For a clear work with several records, use one verified existing record for the collection where possible, document the identities and leave the other records in place. Word can still refer to other keys; a selection for the collection does not rewrite those fields.

## Missing sources and the writing plan

Research missing works at primary sources: publisher/DOI, the official institution, proceedings or repository. Record title, creator, date/version, identifier and URL; follow the project's additional rules for checking sources. Keep the access date of a website and the publication year apart; do not invent an unknown publication date. A metadata record, an obtained full text and a full-text index are separate results.

Create the expected list of works and keys and a concrete writing plan:

- existing keys with an **additive** target membership;
- records to be created after the duplicate check, with checked metadata;
- unresolved places and places outside the commission;
- optional metadata corrections as a scope of their own.

Inspect the current connector’s capabilities for creating collections, adding records and updating memberships. Verify write access before modifying the target. For read access and pagination, consult the [Zotero Local API](https://www.zotero.org/support/dev/web_api/v3/local_api).

Keep existing memberships. In a repeat run, add missing memberships; report unexpected extra holdings visibly. Only an explicitly commissioned reconciliation to an exact target set includes removing existing memberships. After an unclear write response, first read the current state, then repeat only the missing operations. No repeated import attempts without a duplicate check.

## Readback as the condition for finishing

Compare all expected keys with the actual collection. For an additive update, compare with `previous keys ∪ confirmed additions`, not with a historical number. Report missing, additional and unresolved mappings separately.

For reused records, compare the previous metadata and memberships with the state afterwards. For new records, check every relevant native field: item type, title, authors/corporate authors, date, DOI/URL, institution/website and access date. A CSL date that ended up as free text in `Extra` does not fill the access date field.

For pure collection work, compare the manuscript hash before and after. Report a file changed by parallel user work as a deviation, not as your own change, and do not reset it. Save the mapping, the evidence for new records, the open holdings and the readback report. The new inventory reflects the state of the document. A collection maintained additively may also contain older members; a newly created collection contains the confirmed target set of this run. Later Word changes are only taken into account by a new commissioned reconciliation.
