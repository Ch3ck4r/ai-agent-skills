Parts of this README were generated with LLM-Agents

# PowerPoint Presentation Workflow

Plan, build or review a PowerPoint deck. Start with the slide sequence and the message of each slide, then develop the text and layout.

[Presentations in the skill catalog](https://github.com/Ch3ck4r/ai-agent-skills#presentations)

## What to provide

Supply the audience, objective, source material and existing deck or template.

## What you get

A reviewed outline or an editable deck, depending on the request. Existing comments and working notes can be brought into the revision process.

## Example request

> Build a workshop deck from this outline and template. Start with the slide sequence and agree the key message of each slide.

## Requirements

The deck helpers use Python 3 and `python-pptx`. For slide previews, use LibreOffice or PowerPoint on Windows through `pywin32`, then `pdftoppm` or PyMuPDF. Contact sheets also need Pillow.

## Installation

### Command line

From the target project, run the command for your agent with a GitHub CLI version that includes `gh skill install`. To install across your projects, change `--scope project` to `--scope user`.

**Codex**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Presentations/pptx-presentation-workflow" --pin 2026-12-02-p1 --agent codex --scope project
```

**Claude Code**

```sh
gh skill install Ch3ck4r/ai-agent-skills "skills/Presentations/pptx-presentation-workflow" --pin 2026-12-02-p1 --agent claude-code --scope project
```

### Install by prompt

Paste the prompt for your agent into a local session with access to the project and GitHub.

**Codex**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/pptx-presentation-workflow.zip> and install the complete `pptx-presentation-workflow/` folder under `.agents/skills/` for this project. Ask before replacing an existing copy. Verify that `.agents/skills/pptx-presentation-workflow/SKILL.md` exists and show its path.

**Claude Code**

> Download <https://github.com/Ch3ck4r/ai-agent-skills/releases/download/2026-12-02-p1/pptx-presentation-workflow.zip> and install the complete `pptx-presentation-workflow/` folder under `.claude/skills/` for this project. Ask before replacing an existing copy. Verify that `.claude/skills/pptx-presentation-workflow/SKILL.md` exists and show its path.

### Manual installation

Download [pptx-presentation-workflow.zip](https://github.com/Ch3ck4r/ai-agent-skills/releases/latest/download/pptx-presentation-workflow.zip) from the latest release. Upload it in Claude’s skill manager, or extract the complete `pptx-presentation-workflow/` folder under `.agents/skills/` for Codex or `.claude/skills/` for Claude Code.

For CLI installation from an extracted folder, see the [repository installation guide](https://github.com/Ch3ck4r/ai-agent-skills#installation).

## References

[Workflow](SKILL.md) · [Build and review guidance](references/pptx-build-and-qa.md)

## License

[MIT license](LICENSE).
