# Templates and style guides

Applies from step 0 (search) to step 4 (layout). Principle: the formatting comes from the master and the placeholders of the template. Format by hand only where shapes of your own are needed (grids, arrows, stamps). This skill ships no template and no company profile; templates and style guides come from the user's context.

## 1. Search at the start (step 0)

Look only in the given context:
- files attached or named in the conversation;
- the deck being worked on: its master, layouts and theme, and its folder;
- the project folder and the sources the user has connected for this work.

Look for templates (`.potx`, `.potm`, `.thmx`), master and sample decks (`.pptx` with "template" or "master" in the name), style guides (PDF, PPTX or DOCX with "style guide", "brand", "corporate design" or "CI" in the name) and logo or icon sets. Folder and file names may be in the user's language, for example German "Vorlagen" or "Styleguide".

Do not search the user's whole computer, mailbox or drive beyond that context.

Report what you found in one short list and ask in the same round:

> Found: `<file>` (template, 16:9, two variants) · `<file>` (style guide). Proposal: `<template>`, variant `<…>`. Shall I use it? If there are further templates or style guides I should follow, please add them.

If nothing was found:

> I found no template or style guide. Do you want to provide one? Otherwise I keep to the master of the existing deck (for a new deck: a neutral 16:9 layout).

Note the decision (template file, variant, style guide) in step 1 under the assumptions; it applies to step 4.

## 2. Analyzing a template

- `python scripts/analyze_template.py TEMPLATE.potx` prints slide size, layouts with placeholder idx, theme colors and fonts; `--empty new.pptx` creates an empty deck without the sample slides that many templates contain; `--pptx copy.pptx` creates a `.pptx` copy.
- Choose layouts by name, not by index; templates order them differently. If names and placeholders differ from the style guide, the output of `analyze_template.py` applies.
- If a template family has variants (for example white and black content slides), propose the one that the style guide names as the default, otherwise the light one, and ask.
- Templates of one family can differ in size although both are 16:9 (for example 13.333 × 7.5 in and 10 × 5.625 in). When moving content from one to the other, scale positions and sizes by the ratio of the widths (here 0.75) and check the font sizes afterwards.

## 3. Taking the rules from the style guide

Note in a few lines, in the conversation or, if the user wants to keep it, in the project (never in this skill):
- fonts and sizes for cover title and subtitle, slide title and subtitle, body text (single column, two columns, side text) and their minimum sizes;
- colors: corporate colors, theme accents, highlight color, each with its use;
- bullets, highlighting, capitalization of titles;
- footer, copyright, classification, logo and slide number (usually in the master);
- rules for images and backgrounds.

## 4. Without a template

- Existing deck: its master and layouts.
- New deck without a template: python-pptx's default template is 4:3; first set 16:9 (`prs.slide_width = Inches(13.333)`, `prs.slide_height = Inches(7.5)`) and keep the design plain: one font family, titles 28–32 pt, body text at least 14–16 pt, one accent color plus gray.

## 5. Recurring design elements

- **Color coding per pillar or topic:** set it once, identical on the overview and the detail slides.
- **"To be discussed" stamp:** rectangle in an accent color, rotated by about 12–22°, white bold text 18 pt. It is content and stays in the version for the discussion.
- **Working notes:** rectangle `#FFC000`, not rotated, black text. Never in the final result.
- **Footer, copyright, classification, logo, slide number:** come from the master or its placeholders; never add them again (common error: a double footer).
- **Colors through theme references** (`MSO_THEME_COLOR.ACCENT_1` …), not as fixed RGB values, so that the deck matches the master. Exception: working notes in `#FFC000`.
- **Images:** web-optimized, not pixelated; for full-screen backgrounds use the template's transparent areas.
