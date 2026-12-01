---
name: project-glossary
description: >-
  Define project terms and check whether documents use them consistently. A request
  only to translate an existing glossary belongs to ordinary translation. Use this
  skill to build, extend or apply an agreed glossary from project files and chats,
  map competing terms to definitions, or check terminology in specifications,
  reports, policies, deliverables and code.
license: MIT
metadata:
  version: "1.1.2"
---

# Project Glossary

One concept, one term, one meaning, in every document, diagram, UI string and line of code the project binds to it. The glossary defines; the check proves.

| Output | Role |
|---|---|
| Glossary | Definitions for people and AI systems, kept where the project keeps its rules |
| `glossary-check.csv` | The testable half: each rejected variant, the term it maps to, and whether it is wrong everywhere or only in one sense |
| Change report | What alignment changed and why, what it left on purpose, and what only the user can decide |

Reports follow the language of the user and the conversation; the glossary follows the language or languages of the documents it governs.

## Modes

A language change alone needs a translation. Use the glossary workflow when the user
also asks to define a concept, select approved terms or enforce an agreed vocabulary.

Decide the mode first.

| Mode | When | Do |
|---|---|---|
| **check** | someone asks whether documents still follow the glossary | run the check, then read what changed since the glossary's revision for new variants and new senses (steps 2–3); draft any new check-list rows in a scratch copy and propose them in the report; change nothing, the check list included |
| **update** | a glossary exists and new concepts or decisions have arrived | revise only the affected entries and their check rows, then align and check what they touch |
| **align** | the glossary is agreed and documents must follow it | steps 5–6 |
| **build** | no glossary exists | steps 1–6 |

Prefer **update** over **build**: accepted entries record decisions the user made, and rebuilding loses them.

## 1. Scope

Settle these before reading for terms:

- **Binding documents** are aligned; **sources** are only read (literature, client originals, other people's documents, superseded versions).
- **One authoritative copy** per binding document. Where a live document, an export and a repository copy sit at different revisions, align the authoritative one and list the stale copies in the report.
- **Languages.** When the documents use two, the glossary gives both forms.
- **One home for the glossary**: a section of the governing document, a `GLOSSARY.md`, or `CONTEXT.md` in a repository that already uses that convention (then keep its format and add only the fields it lacks, such as the other language or the source). Other documents point to it rather than copy it.

## 2. Collect candidates

Read the binding documents in full, then the sources that carry decisions or show how people actually refer to things: decision logs, the chats in which terms were negotiated (search past chats where the platform allows), the user's own prompts and messages, prompts written for other AI systems, existing glossaries or definition sections, and the external definitions the domain is bound by, such as law, standards and client templates.

The user's prompts show the everyday words they use for each concept. Record those words as variants, so any reader, human or AI, can map them to the defined term. Never edit a chat. The glossary binds the documents and the prompts other systems read, not how the user talks; point out an everyday word only when it names a different concept.

A candidate is a term that is specific to the project or its domain, occurs in more than one form, or carries a decision. General vocabulary stays out however often it occurs.

For each candidate note its forms, where and how often each occurs, the senses it is used in, and any definition already given. Then look for the two defects a glossary exists to remove:

- **Synonyms**: several words for one concept, such as "label" and "classification" for the same level. Merge variants only after testing that they name the same thing in every use. Words used interchangeably for different concepts, such as "anonymisation" and "pseudonymisation", stay two entries, and each wrong use is flagged.
- **Homonyms**: one word for several concepts. "Per task" meaning per job in one place and per client in another needs two terms, not one replacement. No search finds a homonym, because the word looks the same each time. Read the uses of each frequent term and put its definition in its place: where the sentence stops making sense, the term carries a second sense. Further clues are different attributes or relations ("the key is rotated yearly" against "the key says which code stands for whom") and definitions that differ between documents. To collect every use of a suspected homonym, run the check script from step 6 with the term itself as a single `sense` row.

Test the glossary's own heading as well: if "Glossary" already names something in the project, call the section "Key terms" (in German documents "Begriffsbestimmungen").

## 3. Decide

Settle each term and definition in this order of precedence:

1. A decision the user has made, in a document, decision log or chat. Cite where.
2. A binding external definition: law, standard, client template. Cite article or clause, and keep its legal meaning rather than loosening it in paraphrase.
3. The dominant, least ambiguous usage in the binding documents.
4. Your proposal, marked `proposed`.

Ask only where steps 1–3 leave a real choice, or where a user decision conflicts with a binding definition. Put those questions in one short list, each with its options, what each would change, and your recommendation. Never settle such a conflict silently.

Every homonym goes on that list, because renaming one of its senses changes documents and code. Its recommendation names the senses, each with one example location; the sense that keeps the word, usually the one a binding definition or most uses support; and a new term for each other sense. Check each new term against the glossary and the documents before proposing it, so the fix does not create the next collision. It stays `proposed` until the user accepts it.

## 4. Write the glossary and the check list

One row per concept, grouped under subheadings when clusters emerge, then an abbreviation list if the documents use many:

| Term | Other language | Meaning | Avoid | Source |
|---|---|---|---|---|

- **Term**: the canonical form in the main language of the documents.
- **Other language**: the established equivalent, when both languages are in use.
- **Meaning**: one or two sentences on what it is, not what it does or how it is built. Add a usage limit where one exists: "never used for the restore step".
- **Avoid**: rejected variants, comma-separated. A variant that maps to different terms by sense names them: `per task (→ per job or per client)`. A word that stays right in another sense, often another defined term, carries that sense: `key (only for cryptographic keys)`.
- **Source**: a decision ID, a clause, or `proposed`.

Date or number the glossary's revision.

Then write `glossary-check.csv` with the columns `variant,canonical,kind,note`, one row per avoided variant:

- `kind` is `word` when the variant must not occur at all, and `sense` when it is legitimate elsewhere and every hit needs a look. A variant that is itself a defined term is always `sense`.
- Add the forms the Avoid cell implies without spelling out: the other language, US and UK spelling, and German compounds as a `re:` row such as `re:\bplatzhalter\w*`. Common inflected endings are matched without extra rows.
- Keep the file next to the glossary when the project has a folder or repository, otherwise in scratch. Whenever an entry changes, change its rows in the same step.

## 5. Align

Align settled terms. A term still marked `proposed` is aligned only if the user asked for alignment in the same request, and the report names it so they can reverse it. A term with an open decision waits.

Work through the check list, not from memory, and decide each hit in its context. Never run a blind find-and-replace.

- **Replace** when the variant means the defined concept: choose the canonical term for that sense and repair the grammar the swap touches (article, gender, case, agreement, in German above all).
- **Keep** when the word is meant in another sense or sits in a protected span.
- **Flag** when the swap would change what a statement claims. Turning "anonymised" into "pseudonymised" changes a legal consequence; that is the author's call, not a wording fix.

Cover every surface: body text, headings, tables, captions, diagram and figure labels, speaker notes, UI strings, file names cited in the documents, the project's prompts (handoff prompts, agent instruction files such as `CLAUDE.md` or `AGENTS.md`, system prompts, prompt templates), and code identifiers if the user put code in scope. Prompts need the most care: an AI takes each term in a prompt literally, so a variant there can come back as a second concept in code, tests or output. Where the project's agent instructions do not yet point to the glossary, propose a one-line pointer, so later sessions read the user's everyday words in the glossary's sense.

**Protected spans** are never edited; a conflict inside one goes into the report as a recommendation. They are direct quotations; citations, reference lists and titles of works; legal text; text that records someone's position, such as the user's answers in a decision log, comments or minutes; and names of things outside the documents, such as the product, repository, project or files.

Log every change: location, old → new, glossary entry. In a `.docx` make them tracked changes, with the `word-redline` skill where it is installed (it protects fields, cross-references and other authors' changes), otherwise with whichever docx skill is available; elsewhere the log is the record.

## 6. Check

Run the check over all binding documents after aligning, and in **check** mode before anything else. Export collaborative documents to Markdown first. A glossary that sits inside a checked document matches its own Avoid column; count those hits once as expected.

Run `python3 <skill folder>/scripts/term_check.py glossary-check.csv <files or folders>`, with the folder this file was read from (standard library only). It lists every hit and ends with the files it checked, skipped and could not find, and with the number of files of other types in the named folders, which it does not read. Exit code 0: files were checked and no `word` hits remain; 1: `word` hits remain; 2: the call was invalid (a missing path, a file named directly whose type it cannot read, a file it could not read, no file left to check, or a check list without the columns `variant`, `canonical`, `kind`, without rules, with an unknown kind or a bad regular expression). With exit code 2 the result is incomplete: fix the call and run it again before reporting anything as checked.

Done means: no `word` hits, or each remaining one in the report with its reason; every `sense` hit looked at. Then read once for the error the script cannot see: a canonical term used in a sense its definition excludes.

## Report on completion

1. **Glossary**: entries added or changed, where it lives, revision.
2. **Open decisions** for the user, each with its options and your recommendation; homonyms first.
3. **Alignment**: changes per document, as tracked changes or the log; `proposed` terms that were aligned.
4. **Check**: counts, and every remaining hit with its reason.
5. **Outside the documents**: stale copies, external names that contradict the glossary, statements whose claim a term change would alter.