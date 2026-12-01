# Project profile `decision-help-brief.json`

The profile holds everything that sets one project apart from another. It lives in the project, not in the skill, ideally in the project root. It is found in the plan's folder or, if the project folder belongs to the given context, with `--root` up to that folder's root. Paths in it are relative to the profile's folder. Keys starting with `_` are comments.

The check script reads only the fields with "script" in the second column. The agent reads all others while writing. A missing field takes its default.

## Fields

| Field | Reader | Meaning | Default |
| --- | --- | --- | --- |
| `profile` | agent | Version of the profile format | `1` |
| `project` | agent | Name of the project | – |
| `language` | script, agent | Language of the brief, such as `en` or `de`; the script picks its standard labels by it | language of the plan |
| `address` | agent | Address of the reader: `informal` or `formal` (in German `du` or `Sie`) | `informal` |
| `plan.pattern` | agent | Pattern of the plan files, such as `docs/phase-*-plan.md` | – |
| `plan.selection` | agent | Which plan applies if the request names none | highest number in the file name |
| `plan.target` | agent | Renaming from plan to brief, with `replace` and `with`: `{"replace": "-plan.md", "with": "-decision-help-brief.md"}` | `<plan>-decision-help-brief.md`; an existing `<plan>-entscheidungshilfe.md` is updated |
| `plan.title` | agent | Title; `{number}` is the number in the plan's name (earlier `{nummer}`), `{plan}` the plan's title | "Decision help brief: {plan}" |
| `plan.item_types` | script | List of item types with `prefix` (or `id_pattern`), `singular` and `table` (heading in the plan) | from the plan: Q = Open question, P = Change proposal, or the German F = Offene Frage, V = Änderungsvorschlag |
| `plan.row_pattern` | script | Pattern of a plan line that defines an item; `{id}` stands for the ID | table row `^\|\s*({id})\s*\|` |
| `plan.columns` | agent | Columns for `evidence` and `blocks` | `Section`, `Blocks` (German plans: `Abschnitt`, `Blockiert`) |
| `plan.milestones` | agent | Where the milestones are | – |
| `sources` | agent | List with `file`, `role`, `always_read`, `references`, `answers`, `revision`, `live` | – |
| `glossary` | agent | `file`, `section`, `term_column`, `avoid_column` | – |
| `project_rules` | agent | Files with the project's rules | `AGENTS.md`, `CLAUDE.md` |
| `sample_values` | agent | Invented names and values for examples | only recognizably invented ones |
| `overview` | agent | Content of "The project in five minutes" | see SKILL.md |
| `diagram` | agent | `mermaid` or `none` (earlier `keins`) | `none` |
| `invocation` | agent | How the team calls the skill, for "When you have answered" | forms for Claude Code and Codex |
| `required_notes` | script | List with `when` (pattern), `sentence` and optionally `columns` (pattern for column names in the plan) | – |
| `avoid` | script | List with `pattern` and `note` (message of the script) | – |
| `negated_only` | script | List with `pattern`, `negation` and `note` | – |
| `labels` | script | Headings and part names, see below | by language |
| `checks` | script | `required_parts` and `required_notes`, each `true` or `false` | both `true` |
| `commit` | agent | Rule for committing | only on explicit request |

Patterns are Python regular expressions. `(?i)` at the start ignores case. In JSON every backslash is doubled: `\\b` stands for `\b`.

A required note applies to every open item whose plan row matches `when`. With `columns`, only the columns whose name matches count, such as `^(Question|Proposal)$`; then a word in the column "Reason" triggers nothing.

## Labels

English standard form:

```json
"labels": {
  "answer_sheet": "Answer sheet",
  "answer_column": "Your answer",
  "plan_version": "Plan version",
  "decided": "Decided:",
  "parts": ["In short:", "What is this about?", "Why it matters:", "Options:",
            "Recommendation:", "If nobody decides:", "How to answer:", "More:"],
  "parts_decided": ["In short:", "More:"]
}
```

German standard form, used with `"language": "de"`:

```json
"labels": {
  "answer_sheet": "Antwortbogen",
  "answer_column": "Deine Antwort",
  "plan_version": "Plan-Stand",
  "decided": "Entschieden:",
  "parts": ["Kurz gesagt:", "Worum geht es?", "Warum ist das wichtig?", "Die Möglichkeiten:",
            "Empfehlung:", "Wenn niemand entscheidet:", "So antwortest du:", "Mehr dazu:"],
  "parts_decided": ["Kurz gesagt:", "Mehr dazu:"]
}
```

For any other language, set all labels in the profile; otherwise the English ones apply. The agent translates the remaining headings. The check script does not read them.

## German standard form of the other parts

| Part | English | German |
| --- | --- | --- |
| Title | Decision help brief: <plan> | Entscheidungshilfe zu <Plan> |
| Head | Generated with the skill `decision-help-brief` <version> from [`<plan>`](<path>). Plan version `<stamp>`. Based on <source>, revision <r>; <sentence on the live version>. Created on <date>. | Erzeugt mit dem Skill `decision-help-brief` <Version> aus [`<Plan>`](<Pfad>), Plan-Stand `<Stempel>`. Grundlage ist <Quelle>, Revision <r>; <Satz zur Live-Fassung>. Erstellt am <Datum>. |
| Headings | How to use this document · The project in five minutes · Words you need to know · Answer in this order · Part <letter>: <topic> · When you have answered | So nutzt du dieses Dokument · Das Projekt in fünf Minuten · Wörter, die du kennen musst · In dieser Reihenfolge antworten · Teil <Buchstabe>: <Thema> · Wenn du geantwortet hast |
| Columns of "Answer in this order" | Part, Items, Waiting for it | Teil, Punkte, Wartet darauf |
| Columns of the answer sheet | ID, What it is about, Recommendation, Your answer | ID, Worum es geht, Empfehlung, Deine Antwort |
| Own recommendation | Suggestion of this brief: | Vorschlag dieser Erklärung: |
| Live version not read | Live document not checked | Live-Dokument nicht geprüft |
| No plan version | Plan version not determined | Plan-Stand nicht ermittelt |
| Item types | Q = open question, P = change proposal | F = offene Frage, V = Änderungsvorschlag |

## Creating a profile for a new project

1. Copy `assets/profile-template.json` as `decision-help-brief.json` into the project root.
2. Adapt item types and row pattern to the plan. If the items stand in headings instead of tables, use for example `"row_pattern": "^##\\s+({id})\\b"`.
3. Enter sources, glossary, project rules and sample values.
4. Derive `avoid` from the glossary: one rule per excluded word in the language of the brief, with its inflected forms. If the avoid column is in another language than the brief, translate the words.
5. Trial run: `check.py --profile decision-help-brief.json <plan> <brief>`. If there is no brief yet, use an empty file: the count "IDs in the plan" shows whether the row pattern matches.
6. Show the profile to the user. It applies only after they agree.

## Earlier version (`entscheidungshilfe`)

Version 2 of this skill was called `entscheidungshilfe`. Its profiles keep working:

- The file name `entscheidungshilfe.json` is still found; `decision-help-brief.json` wins if both exist.
- The German keys are still read. If a profile holds both forms of a key, the English one wins. Earlier key → key: `profil` → `profile`, `projekt` → `project`, `sprache` → `language`, `anrede` → `address`, `muster` → `pattern`, `auswahl` → `selection`, `ziel` → `target` (`ersetze` → `replace`, `durch` → `with`), `titel` → `title`, `punktarten` → `item_types` (`praefix` → `prefix`, `einzahl` → `singular`, `tabelle` → `table`, `id_muster` → `id_pattern`), `zeilenmuster` → `row_pattern`, `spalten` → `columns` (`belege` → `evidence`, `blockiert` → `blocks`), `meilensteine` → `milestones`, `quellen` → `sources` (`datei` → `file`, `rolle` → `role`, `immer_lesen` → `always_read`, `verweise` → `references`, `antworten` → `answers`), `glossar` → `glossary` (`abschnitt` → `section`, `spalte_form` → `term_column`, `spalte_vermeiden` → `avoid_column`), `projektregeln` → `project_rules`, `beispielwerte` → `sample_values`, `ueberblick` → `overview`, `diagramm` → `diagram`, `aufruf` → `invocation`, `pflichthinweise` → `required_notes` (`wenn` → `when`, `satz` → `sentence`), `vermeiden` → `avoid` (`hinweis` → `note`), `nur_verneint` → `negated_only` (`verneinung` → `negation`), `beschriftungen` → `labels` (`antwortbogen` → `answer_sheet`, `antwortspalte` → `answer_column`, `planstand` → `plan_version`, `entschieden` → `decided`, `teile` → `parts`, `teile_entschieden` → `parts_decided`), `pruefungen` → `checks` (`pflichtteile` → `required_parts`).
- An existing brief `<plan>-entscheidungshilfe.md` is updated in place, with its answers.
- The check script still accepts the German option names `--profil`, `--wurzel`, `--vorher` and `--stempel`.
