# Building and checking the PPTX (step 4)

Contents
- 1. Tools
- 2. Preparing the template
- 3. Building slides
- 4. Working in existing decks
- 5. Rendering
- 6. QA checklist
- 7. Versioning and handover

## 1. Tools

- Python 3 with `python-pptx` (and `lxml`, which comes with python-pptx), optionally Pillow.
- Rendering: LibreOffice (`soffice`), on Windows alternatively PowerPoint through `pywin32`; images through `pdftoppm` or PyMuPDF.
- Scripts in `scripts/` (call with `python scripts/<name>.py --help`):

| Script | Purpose |
|---|---|
| `analyze_template.py` | open `.potx`/`.pptx`, print layouts with placeholder idx, theme colors and fonts; `--empty` creates an empty deck without sample slides, `--pptx` a `.pptx` copy |
| `working_notes.py` | list yellow working notes (`#FFC000`) and speaker notes per slide; `--remove` writes a cleaned copy |
| `pptx_helper.py` | duplicate, move, delete, hide slides (as a module or from the command line) |
| `render_slides.py` | PPTX → PDF → PNG per slide, `--overview` for a contact sheet |
| `feedback.py` | read comments per slide (classic and modern, with replies and status); `--compare DELIVERED.pptx` shows the user's own changes; `--remove TARGET.pptx` writes a copy without comments |

None of the scripts overwrites the file it reads.

## 2. Preparing the template

python-pptx does not open `.potx` directly (different content type). Therefore:

```bash
python scripts/analyze_template.py "Template.potx" --empty new.pptx
```

The script removes the sample slides cleanly (including media no longer needed) and lists the layouts. Then choose layouts by name. Which template applies and what its style guide says: `references/templates-and-style.md`.

## 3. Building slides

```python
from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.enum.dml import MSO_THEME_COLOR

prs = Presentation("new.pptx")

def layout(name):
    return next(l for m in prs.slide_masters for l in m.slide_layouts if l.name == name)

s = prs.slides.add_slide(layout("Title and Content"))   # layout names and idx: analyze_template.py
s.shapes.title.text = "TIMELINE OF THE SWITCH"
tf = s.placeholders[1].text_frame                       # body; the idx differs per template
tf.text = "First point"
p = tf.add_paragraph(); p.text = "Second point"; p.level = 0
prs.save("deck_v1.pptx")
```

Rules:
- Fill the template's placeholders where the layout fits; font sizes and colors inherit from the master. Do not hard-override what the placeholder provides.
- For grids (W-questions, pillars, roles) use a title-only layout and shapes of your own. Colors through theme colors: `shape.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1`.
- Text frames: `word_wrap = True`, set insets deliberately, keep to the minimum font sizes of the style guide (`references/templates-and-style.md`). Rather cut text ([Should] content) than shrink the font below the minimum.
- Do not rely on `MSO_AUTO_SIZE` – always render the result.
- Calculate positions relative to the slide size (`prs.slide_width`, `prs.slide_height`), since templates differ in size.
- Speaker notes: `s.notes_slide.notes_text_frame.text = "…"`.

## 4. Working in existing decks

```python
import sys
sys.path.insert(0, "scripts")            # path to this skill's scripts folder
from pptx import Presentation
from pptx_helper import duplicate_slide, move_slide, delete_slide, hide_slide, remove_shape

prs = Presentation("deck.pptx")
new, notes = duplicate_slide(prs, 11)    # slide 12 (0-based 11) -> the copy becomes slide 13
hide_slide(prs.slides[11])               # keep the original hidden until approval
prs.save("deck_v2.pptx")                 # never overwrite the original
```

- Before every change: `python scripts/working_notes.py deck.pptx` and render. The list of notes is the basis for the proposal to the user.
- "Work only in copies of original slides": duplicate the original, edit the copy, hide the original; after approval delete the originals (`delete_slide`). `delete_slide` renumbers the remaining slide parts, so that slides added afterwards in the same session get free part names.
- Duplicating shares pictures and copies charts, OLE objects, SmartArt and tags. Animations and transitions are carried over, comments are not.
- Remove note boxes after implementation: `python scripts/working_notes.py deck_v2.pptx --remove deck_v3.pptx` and check the output.
- Read content from image slides (screenshots, grouped graphics) visually. For groups, text extraction often gives a different order than the visual.

## 5. Rendering

```bash
python scripts/render_slides.py deck_v2.pptx --out render --overview
```

Then actually look at the PNGs or the contact sheet. LibreOffice differs slightly from PowerPoint in fonts and effects; when in doubt, note borderline cases (tight space) as a check point for the user. Without a renderer: hand the visual check in PowerPoint to the user as an open point.

## 6. QA checklist (before every handover)

**Content**
- Every slide carries its approved key message; the common thread can be read through the titles.
- Numbers, dates, deadlines, article and standard references match the source; facts that change carry "as of …".
- Interpretation is recognizable as such, open points are marked.
- No client names or confidential details in generic material.

**Language**
- Spelling checked; typical errors: missing or swapped letters in long words, a missing space after a comma, singular and plural mixed up; in German decks also long compounds ("Produklebenszyklus") and shared word parts ("Konsistenz- und Qualitätssicherung").
- Uniform terms and spellings across all slides, uniform capitalization in titles.

**Layout**
- No text overflow, no overlaps, nothing outside the slide.
- Sufficient contrast (especially text on strong accent colors).
- Consistent alignment and spacing; equal elements the same size.
- Color coding per pillar or topic identical everywhere.
- Footer, logo and slide number only once (from the master).

**Process**
- All working notes implemented or reported as open; note boxes removed.
- Original slides removed or hidden as agreed.
- Saved as a new version; original unchanged.
- Final version: status slide removed, no review comments left in the deck (`feedback.py --remove`).

## 7. Versioning and handover

- File name: the previous name plus `_v2`, `_v3` … Keep working versions with notes and the cleaned version apart if the user needs both.
- Handover: file, change log as a table (slide | change | reason), open points and "To be discussed" passages, an addendum for the project map if applicable.
- Feedback: before every new version, read the user's version: `python scripts/feedback.py <user's version> --compare <delivered version>`; answer as a table slide | comment | implementation.
