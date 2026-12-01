---
name: word-redline
description: "Edit existing Word documents (.docx) with tracked changes and prove the result. At the start, ask for the author name (default: the signed-in user) and the delivery target (default: a copy). Includes backup, lock and timestamp handling and a tested script that protects Zotero fields, cross-references, links and other people's revisions, with a check battery down to the PDF. Use whenever text in an existing .docx that someone reviews or owns is to be changed, and for tracked changes, track changes, redlines, editing the original directly or incorporating corrections. Load together with a docx skill where one is available."
license: MIT
metadata:
  version: "1.1.1"
---

# Word Redline

The goal of a round: every change is visible and can be decided on its own in Word,
"Reject All" restores exactly the starting state, "Accept All" gives exactly the intended
text, and fields (Zotero citations and bibliography, cross-references, tables of contents),
links, comments and other people's changes keep working. Editing without tracking is not a
fallback: whatever cannot be changed with tracking stays unchanged and is reported.

Also load a docx skill if one is available (validator, accept-changes script, comments).
Without one, checks 2 and 4 in section 5 are reported as not run. Rules in the project file
(house style, a fixed author name, the delivery route) take precedence over this skill.

The edits follow the language of the document. Questions and reports to the user follow
the language of the user and the conversation.

## 1. Ask at the start: author name and delivery target

Before the first change, settle both points in one short question (as a choice question
where the interface offers one), each with the default first:

- **Author name.** The default is the name the user is signed in with and works under, for
  example "Jane Doe". Sources in this order: the project file or handover; the user's
  account or profile name; the Word user name on the computer
  (`(Get-ItemProperty 'HKCU:\Software\Microsoft\Office\Common\UserInfo').UserName`, where a
  shell is available there); `personal_name_candidates` from `redline.py info IN.docx`.
  Never propose generic names such as "Guest", "User" or "Author". As an alternative,
  offer the name of the assistant doing the work with the date (for example
  `Claude YYYY-MM-DD`): the round can then be filtered by person in Word; under the user's
  own name that is not possible, and the round is identified by date and id range instead.
- **Delivery target.** The default is a **copy** next to the original
  (`<name>_redline_<YYYY-MM-DD>.docx`). Alternative: directly into the original, only if it
  is not open in Word and after a backup (section 2).

If the current request already names one point, ask only for the other. The answers apply
to the whole session; record the confirmed author name in the project handover, if the
project keeps one, so that it is the default next time. If nobody can be reached (scheduled
run, no answer), the defaults apply and the delivery says so.

**Scope.** Change only the passages you were asked to change, and work at sentence or word
level: replace the words that change, not the whole paragraph. That way the reviewer sees
exactly what is new. Neither accept nor reject other authors' changes unless explicitly
asked to. If cited claims change in substance, check them against their sources before
delivery: with source-claim-check at depth "targeted" or deeper where it is installed,
otherwise by comparing each changed claim with the cited page and saying so in the delivery.

## 2. File on the computer: lock, backup, timestamp

1. **Lock.** List the folder. A Word owner file `~$…` (Word replaces the first one or two
   characters of the name) means the document is open. Then ask the user to close it, or
   deliver a copy. Never write into an original that is open.
2. **Base.** Fetch the file into the workspace and note its modification time (mtime). This
   version is the base of the round.
3. **Backup** before writing into the original: store the unchanged base as
   `Backup_<name>_before_<author>_<YYYY-MM-DD_HHMM>.docx`, in the work package folder or
   next to the original. Never overwrite an older backup; compare the sizes afterwards.
4. **Write back** only with timestamp protection (device tools: `expectedMtimeMs` = the
   noted mtime). If that fails, someone saved in the meantime. Then fetch the new version,
   apply **the same ops.json** again (the operations are anchored to text, not to
   positions) and run all checks again. Operations whose text has gone are reported. Never
   overwrite the newer version, and state the number of re-runs in the report.
5. **Confirm.** List the folder again and check that size and time match the checked file.

Without access to the computer, edit the file provided and deliver it as a file. Then say
explicitly that the original is unchanged.

## 3. Provide the tools

The scripts are in the skill folder under `scripts/`: `redline.py` for changes and checks,
`word_check.ps1` for the cross-check in Word. Call them with their full path or copy them
into the working folder; the commands below give only the file name. Requirements:
Python 3 with `lxml`. For the checks, a docx skill's validator, `pandoc` and LibreOffice
are used where available. `redline.py` edits the main text including tables. It does not
edit footnotes, headers and footers, text boxes or comment contents. Change such passages
with tracking according to a docx skill, or report them.

## 4. Write and apply the changes

1. `python3 redline.py dump IN.docx [--grep text]` shows every paragraph as `P<n>` with its
   editable text. Protected elements appear as `⟦Field:…⟧`, `⟦Link:…⟧`, `⟦Insertion:…⟧`,
   `⟦Deletion:…⟧`, `⟦Comment:⟧`, `⟦Footnote:⟧`, `⟦Tab:⟧`.
2. Write `ops.json` (UTF-8). Copy passages verbatim from the dump. Each passage must occur
   exactly once in the document; otherwise give `context` with a longer text in which
   `find` occurs exactly once.

   ```json
   {"ops": [
     {"find": "governance is", "replace": "governance comprises", "context": "AI governance is the", "note": "more precise verb"},
     {"find": "in order to ", "replace": "", "context": "use in order to ensure"},
     {"after": "risks remain", "insert": " in practice"},
     {"before": "Existing text", "insert": "Note: "},
     {"find": "group A", "replace": [{"t": "the "}, {"t": "Governance Mechanisms", "i": true}, {"t": " group"}]},
     {"paragraph_after": "text in the paragraph before", "insert": "New paragraph.", "like": "text in a paragraph with the desired formatting"},
     {"paragraph_before": "text in the paragraph after", "insert": "New paragraph before it."},
     {"delete_paragraph": "text in the paragraph to delete"}
   ]}
   ```

   Segments with `"i": true` or `"b": true` set italic or bold, for example for group
   names. `false` removes it.
3. `python3 redline.py apply IN.docx ops.json OUT.docx --author "<author name>"` writes
   three files: `OUT.docx`, `OUT.docx.expected.json` with the text expected after
   accepting, and `OUT.docx.report.json`. The report gives "applied" or "refused" with a
   reason for each operation, plus the id range of the round (`first_id`, `last_id`) and the
   changed paragraphs. Exit code 2 means that at least one operation was refused.
   `OUT.docx` must be a different file from `IN.docx`, also under another spelling of the
   path; otherwise the script stops with exit code 3 without writing anything. The output is
   written to a temporary file first and then replaces `OUT.docx` in one step.

**Refused operations.** The script refuses rather than damage anything:

| Reason | What to do |
|---|---|
| text does not occur, or occurs more than once | copy the wording from the dump, lengthen `context` |
| crosses a protected element | split the operation so that the field, link or other person's change stays outside. Never edit field results (citations, bibliography) as text: Zotero overwrites them on refresh, and manual edits mark the field as modified. Correct a wrong source or page through Zotero or report it as a note. |
| bookmark inside the range | place the range so that the bookmark sits at its edge; otherwise a cross-reference breaks |
| last paragraph of a cell, before a table or at a section end | delete the text instead of the paragraph, or choose the neighbouring paragraph |

**Follow-up rounds.** A delivered file gets no nested changes. If the last round has not
been accepted yet, generate the new round again from the same base with a merged
`ops.json`, so that one delivery carries one coherent set of changes. Once the user has
accepted, their file is the new base.

## 5. Check battery (before every delivery)

The results go into `redline_check.md` next to the output.

1. **Self-check:** `python3 redline.py check IN.docx OUT.docx --author A --min-id <first_id>
   --max-id <last_id> --expected OUT.docx.expected.json`, with the id range from the
   report. This way only this round counts, even if the same name already has changes in
   the document. Required: `reject_equals_original`, `accept_equals_expected`, every
   `structure_kept` true (field codes, bookmarks, comments, footnote marks, links, images,
   other people's changes), `broken_xrefs_new` empty, ids unique.
2. **Validator** of a docx skill, if one is installed: `python3 <docx-skill>/scripts/office/validate.py
   OUT.docx --original IN.docx --author A`. It checks the schema and reports every text
   change made without tracking. Without a docx skill, report this step as "not checked: no
   validator available"; checks 1 and 3 still compare the accepted and the rejected text.
3. **Independent view:** run `pandoc --track-changes=accept|reject -t plain --wrap=none` for
   IN and OUT, then `python3 redline.py textcheck --accepted out.accept.txt
   --expected OUT.docx.expected.json --report OUT.docx.report.json --rejected out.reject.txt
   --rejected-base in.reject.txt`.
4. **Rendering:** run `accept_changes.py` (from a docx skill, called from that skill's
   folder) for IN and OUT, export both to PDF with LibreOffice, convert them to text with
   `pdftotext`, then `textcheck --scan out.txt --scan-base in.txt`. Only new "Error!"
   messages count ("Fehler!" in German Word), because LibreOffice already shows some index
   fields as errors in the starting state. Look at the pages with changes as images.
   Without a docx skill, report this step as not run; check 5 renders in Word itself.
5. **Word itself** (recommended before writing into the original and before a submission;
   only on Windows with Word and a shell on the computer): run `word_check.ps1` (in
   `scripts/`) for IN (`-Tag base`) and OUT (`-Tag out`), for example with
   `powershell -NoProfile -ExecutionPolicy Bypass -File word_check.ps1 -Doc <file> -OutDir <check folder> -Tag out`.
   The setting applies to this call only. Then run `textcheck` with `out.word_accepted.txt`,
   `out.word_rejected.txt`, `base.word_rejected.txt` and `--scan out.word_fields_updated.txt
   --scan-base base.word_fields_updated.txt`. The script opens the file read-only in a
   separate Word instance, stops if Word already has documents open, and saves nothing. On
   first use, look at its output files.

If a step cannot run, the report lists it as "not checked: <reason>". "Fully checked" is
used only when all five have run. An accepted version exists only as a separate check
copy; changes are never accepted in the delivered file itself.

## 6. Deliver and report

Tell the user briefly:
- file and place (original or copy, path) and the backup
- author name of the round, id range and number of changes
- refused passages with their reason
- the check result for the five points, and any re-runs because someone saved in between

For the review: read in Word with "No Markup", check individual changes with "All Markup",
and filter by person to see only this round. If the project keeps a handover, write the
entry with file, author name and check result, following project-handover where it is
installed, otherwise the project's own format.
