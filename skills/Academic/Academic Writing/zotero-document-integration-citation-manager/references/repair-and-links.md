# Repairing Zotero fields and checking jump links separately

This instruction supplements [Word fields](word-fields.md). It changes no approval of sources or of the manuscript. The commission, the current backup and the actual revision state remain decisive. A working Zotero field is not an internal hyperlink; a visible author-year label is no proof of a correct field code.

## Diagnosis before repair

1. Back up the saved source file, SHA-256, pending revisions, comments, document preferences and the bibliography configuration. If the file is locked, use a permitted shared read only for the snapshot; it implies no permission to write and no assumption about a saved live state.
2. Capture `begin`, code, `separate`, result and `end` with a field stack that continues across paragraphs. Distinguish the deleted and the active revision view. Report orphaned code, unpaired boundaries, incomplete or concatenated JSON, empty results, duplicate IDs and accidentally displaced codes separately.
3. **Valid JSON is not automatically the right citation.** Per field, compare the visible display, `plainCitation`/`formattedCitation`, `citationItems`, authors/year/locators and URI/work identity. A comparison with the historical field of the same ID is not enough: an intact neighboring code can stand at the wrong place in the text together with its ID.
4. Use historical field codes only as verified repair candidates. Current text, source identity and place must match. Do not blindly fill empty residual fields with earlier displays; this could bring back deleted citations. Check whether the same citation already exists at its new position.
5. Keep `dontUpdate` and explain differences. Historical manual displays, year letters or narrative forms are special cases. Deleting the flag would be an additional change; it must not happen as a general repair.

## Native final check and preservation

Refresh the revision-carrying delivery version itself natively with Zotero and read back the saved result; an identical copy with all pending revisions may protect the main file for this. A check version accepted beforehand plus a field merge is not enough. Leave a missing native check explicitly open.

For a repair of the update function, observe a real change of state: in an isolated check copy, insert a clearly marked library work that was not cited before as a test citation, refresh, check that it is now in the bibliography; then remove only the test, refresh again and check that it is gone. No new library source is needed. A test citation in the `uncited` holdings is not suitable for the absence check. Exclude test markers, test fields and bibliography entries caused by the test before delivery. A test of the Add/Edit Citation interface remains evidence of its own.

Compare before and after: ordinary text outside the fields, source URIs, locators, visible field displays, inserted and deleted texts with author/date, formatting revisions, comment texts and anchors, tables, links and other document parts. Word counts alone are not enough. Merging runs, renumbering IDs and empty formatting markers can change counts without accepting text revisions; show the concrete deltas and do not explain them away as harmless across the board.

Break bibliography changes down by work identity. For a pure conversion, the protection of existing entries from Word fields applies. If the current commission includes restoring regular bibliography updates, entries that are no longer cited can be dropped in line with that commission; works explicitly protected through `uncited` stay. Differences in numbers alone are neither errors nor proof of preservation.

## Navigation in Word and PDF

- Base the work on the updated field and bibliography holdings first. Map targets by title, DOI/identifier and work identity; no mere fuzzy author-year mapping. Take full dates such as `(2023, May 11)` and year letters into account.
- Multiple citations need sub-targets that are mapped traceably. Narrative names can stand outside a year field. Do not change a source URI only to create a navigation. For duplicates in the library, use a documented choice of target bound to the input and target hash only after the identity of the work is proven; this is neither a duplicate cleanup nor a citation correction.
- Deliver hyperlinks/bookmarks as a navigation layer of their own and keep existing field codes, revision boundaries and formatting. Check their native compatibility on the structure actually delivered. **After every Zotero refresh, this extra navigation layer must be regenerated and checked.** A refresh alone does not repair these links. Remaining hyperlink objects prove no valid targets: a refresh can remove just the target bookmarks. This is an extra navigation for the checked state of the document, not a link function permanently integrated with Zotero or repairing itself automatically. The instructions must state this limit explicitly.
- Check the actual Word targets, then export the PDF natively. In the exported PDF, check the link annotations, the internal target pages/positions and the match with the bibliography; actually try selected jumps where an interface is available. Name the file/hash and the scope of the check. A successful export or blue text color proves no PDF link function.

## Recording results

For each repair, record the affected field location, the evidence for the intended source, its display after native refresh and the preservation checks on the delivered document. Record Word bookmarks and exported PDF destinations separately. The [worked citation check](project-evidence.md) shows how two occurrences of the same title can point to different editions.
