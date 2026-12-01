---
name: decision-help-brief
description: >-
  Explain open questions in a plan, concept or specification so another person can
  decide. Use when someone needs a plain-language decision brief, a comparison of
  proposed changes or an answer sheet for a reviewer, even without naming the skill.
  Update the brief when the plan changes. For a request to choose an option on the
  user's behalf, give ordinary advice.
license: MIT
compatibility: Platform-neutral under the Agent Skills standard, written for Claude Code, claude.ai and Codex. The check script needs Python 3.8 or newer; git is optional.
metadata:
  version: "3.0.1"
  updated: "2026-12-01"
  replaces: "entscheidungshilfe 2.0.1"
---

# Decision Help Brief

## Overview

This skill writes a decision help brief for a plan. The brief explains every open question and every change proposal so that someone without project knowledge can answer it. It decides nothing itself: it explains what the plan says, reports the plan's recommendation and marks every recommendation of its own.

What makes a project special is in its profile `decision-help-brief.json`: where the plans are, which item types exist, which sources apply and which words to avoid. This skill holds only the procedure. Fields and defaults: [references/profile.md](references/profile.md). What differs per platform: [references/platforms.md](references/platforms.md).

Reports to the user follow the language of the user and the conversation. The brief follows the request, then the profile's `language`, then the language of the plan.

## 1. Determine profile, plan and target

- **Profile:** the path from the request. Otherwise `decision-help-brief.json` in the plan's folder; the earlier name `entscheidungshilfe.json` counts as well. Only if the given context contains a project folder, also search the folders above, up to its root and never beyond; give this folder to the check script with `--root`. Nothing outside the given context is searched. Paths in the profile are relative to its folder.
- **No profile:** For a one-off run, the defaults and what you can read from plan and project are enough: the item types of the plan (Q = open question and P = change proposal, or the German F and V), the language of the plan, informal address. If the brief is to recur, propose a profile based on [assets/profile-template.json](assets/profile-template.json) and save it only after the user agrees.
- **Plan:** a path in the request, usually to `.md`. Otherwise the plan that matches `plan.pattern`, by the rule in `plan.selection`. If that is ambiguous, ask.
- **IDs** in the request, such as `Q4 P1`, limit the work to these items. Only their sections and answer-sheet rows are rewritten; the rest of the existing document stays.
- **Target:** the plan path, renamed by `plan.target`. Without a rule: `<plan without .md>-decision-help-brief.md` next to the plan. If `<plan without .md>-entscheidungshilfe.md` exists from the earlier version of this skill, update that file instead.

Claude Code appends arguments to this text as a line `ARGUMENTS: …`. In Codex and in chat they are in the message.

## 2. Read before you write

1. The whole plan. Its item rows (`plan.item_types`, usually in tables) are the complete list of items. The columns from `plan.columns` give evidence and order.
2. Every source from `sources`: the parts under `always_read` in full, plus every section and decision an item names. Note revision and live version if the source names them.
3. The live version, if a tool can read it. If it is newer, take the changes into account and name the new revision in the head. If you cannot read it, write in the head: "Live document not checked".
4. The project rules from `project_rules`, otherwise `AGENTS.md` and `CLAUDE.md` where present. They take precedence over this skill.
5. The existing brief, if there is one. Keep every filled-in answer and every "Decided" mark. Before replacing the brief, save a verified copy at the backup location the user chose or the project specifies. Use a fresh filename. If no location is specified, write the updated brief as a new version alongside the original. In step 5.1, pass the saved copy or the untouched original to `--before`.
6. Answers: if an item is answered in the plan, in an answer column of a source (`answers`) or in the current conversation, it counts as decided.
7. The plan version: `python3 <skill folder>/scripts/check.py --stamp <plan>`. This gives the short hash of the last commit if the plan is unchanged in git, otherwise `sha256:` and twelve characters. If you can run neither Python nor git, write "Plan version not determined" and say so in the report.

`<skill folder>` is the folder you read this file from.

## 3. Structure of the document

The document has exactly these parts, in this order. Headings and bold part names appear here in the English standard form; the German standard form is in [references/profile.md](references/profile.md). A profile can change them under `labels`, for example for another language.

1. `# <Title>` from `plan.title`, otherwise "Decision help brief: <title of the plan>".
2. A head as a quote: "Generated with the skill `decision-help-brief` <version> from [`<plan>`](<relative path>). Plan version `<stamp>`. Based on <source>, revision <r>; <sentence on the live version>. Created on <date>." The version is at the top of this file under `metadata`. The form "Plan version `<stamp>`" is required; the check script reads it. Without a source with a revision, the third sentence is dropped.
3. An introduction in two to three sentences: how many items of each type there are, which must be answered before the next milestone, and that an answer sheet is at the end.
4. `## How to use this document`: four numbered steps and the difference between the item types, such as question (Q) and proposal (P).
5. `## The project in five minutes`: what `overview` in the profile asks for. Without it: what the project is about, the core flow as a numbered list, what the plan delivers and how it is measured. A small diagram only if `diagram` provides for one.
6. `## Words you need to know`: a table with one sentence per word. Only words the explanations use, in the form from the profile's glossary.
7. `## Answer in this order`: a table with the columns Part (as a link), Items and "Waiting for it". The parts are ordered by the earliest milestone their items block. If the plan names no blocks, order by topic and by order in the plan. Items that belong together, such as a proposal and the question about it, stand in the same part.
8. Per part `## Part <letter>: <topic>` with one or two sentences of introduction. Inside, per item `### <ID> <question or statement in everyday language>` with exactly these bold-led parts:
    - **In short:** one sentence.
    - **What is this about?** First the problem, then the proposal. Every technical term is explained where it first appears. Add an example.
    - **Why it matters:** the consequence for the project, security, cost or measurement.
    - **Options:** A, B, C, each with its consequence.
    - **Recommendation:** the plan's. If the plan has none, write "Suggestion of this brief:" with the reasons. Then every required note that `required_notes` asks for this item, such as "This is not legal advice."
    - **If nobody decides:** what the plan then does and which milestone waits.
    - **How to answer:** an answer to copy.
    - **More:** sections of the sources, decisions, plan sections, related IDs.

    A decided item gets the line "**Decided:** <answer>" under its heading and after it only "In short" and "More". If two items belong together, the full explanation stands with the first. The second refers to it, explains only what is new and keeps all parts in short form.
9. `## Answer sheet`: a table with the columns ID (as a link), "What it is about", Recommendation and "Your answer", in document order.
10. `## When you have answered`: three steps. The answers go into the plan. The user carries proposals for a source over into the source or its live version. Then the brief runs again, also for single IDs; give the call from `invocation` in the profile, otherwise in the forms for Claude Code and Codex.

## 4. Writing rules

- The reader is smart but new to the project. They know neither the sources nor the code.
- The first sentence of every section states the core point.
- Sentences preferably under 20 words, active, in the language and address of the brief (default: the plan's language; in German the informal "du").
- Numbers, thresholds, section numbers and recommendations come exactly from plan and sources. What is not there is not invented but named as open.
- Examples only with the values from `sample_values`. Without the list, only recognizably invented values. Never real people, companies or customer data.
- Terms in the glossary's form. No expression from `avoid`; expressions from `negated_only` only negated.

## 5. Check and finish

1. Run the check script:
   `python3 <skill folder>/scripts/check.py [--profile <profile>] [--root <project folder>] [--before <copy>] [--language de|en] <plan> <brief>`
   It must end with "0 findings". Fix every finding and check again. Mention warnings about the plan version in the report. If you cannot run commands, go through the list "Without the check script" in [references/platforms.md](references/platforms.md) by hand and write in the report: "Check script not run".
2. Read the document once as a newcomer: is every technical term explained? Does the problem come before the proposal for every item?
3. Put the document at the target. If you cannot write into the project, for example in a chat without a project folder, deliver it as a file and name the target path.
4. Report in three to five lines: path, number of items, what is new, changed or decided since the last version, and the check result.
5. Commit only if the user asks for it, following the project rules and `commit` in the profile.

## Common mistakes

| Mistake | Fix |
| --- | --- |
| Only the solution explained, not the problem | "What is this about?" starts with the problem |
| Technical term without explanation | Explain it where it first appears or add it to the word table |
| Own number or recommendation passed off as the plan's | Take the plan's recommendation; mark your own as "Suggestion of this brief" |
| Filled-in answers overwritten | Save the old version first and check with `--before` |
| Heading reworded, links point nowhere | Run the check script again |
| Project knowledge from memory instead of profile and sources | Read profile and sources; name what is missing as open |
