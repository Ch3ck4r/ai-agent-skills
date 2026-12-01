/**
 * Optional Node/docx assembler for study documents: exam-prep guides and
 * past-exam model solutions. The same copy ships with
 * exam-preparation-summary-sheets and past-exam-solutions; keep both identical.
 *
 * Usage:
 *   node build_template.js [--overwrite] output.docx part1.js [part2.js ...]
 *
 * Each part module exports either an array of docx blocks or a function that
 * returns such an array. Copy docx_helpers.js next to the part modules when
 * they use it. The output path is supplied by the caller; no platform-specific
 * directory is assumed.
 *
 * The output must end in .docx and must not be one of the input files. An
 * existing output is replaced only with --overwrite, for a rebuild of your own
 * earlier output; a file someone has edited gets a new name instead. The
 * document is written to a temporary file first and then moved into place.
 *
 * Title, header, creator, description and body font come from DOCX_TITLE,
 * DOCX_HEADER, DOCX_CREATOR, DOCX_DESCRIPTION and DOCX_BODY_FONT (the older
 * names CHEATSHEET_* and EXAM_SOLUTION_* still work). Without them the title
 * and header are the output file name.
 */

const fs = require('fs');
const path = require('path');

const USAGE = 'Usage: node build_template.js [--overwrite] output.docx part1.js [part2.js ...]';

function fail(message) {
  console.error(message);
  process.exit(2);
}

const rawArgs = process.argv.slice(2);
const flags = rawArgs.filter(a => a.startsWith('--'));
const args = rawArgs.filter(a => !a.startsWith('--'));
const unknown = flags.filter(f => f !== '--overwrite');
if (unknown.length) fail(`Unknown option ${unknown.join(', ')}. ${USAGE}`);
const overwrite = flags.includes('--overwrite');
if (args.length < 2) fail(USAGE);

const outputPath = path.resolve(args[0]);
const partPaths = args.slice(1).map(p => path.resolve(p));
if (path.extname(outputPath).toLowerCase() !== '.docx') {
  fail(`The output must be a .docx file: ${outputPath}. ${USAGE}`);
}

// The same file under another spelling of the path (case, links) also counts.
function sameFile(a, b) {
  const caseless = process.platform === 'win32' || process.platform === 'darwin';
  const norm = p => {
    let r = p;
    try { r = fs.realpathSync.native(p); } catch (err) { r = path.resolve(p); }
    return caseless ? r.toLowerCase() : r;
  };
  return norm(a) === norm(b);
}
const inputs = [...partPaths, path.join(path.dirname(partPaths[0]), 'docx_helpers.js')];
for (const input of inputs) {
  if (sameFile(outputPath, input)) fail(`Use a different output path: ${outputPath} is an input file.`);
}
if (fs.existsSync(outputPath) && !overwrite) {
  fail(`${outputPath} exists. Pass --overwrite to rebuild your own earlier output, ` +
       'or choose a new file name. Never replace a file someone has edited.');
}

let D;
try {
  D = require('docx');
} catch (err) {
  fail("The optional Node 'docx' package is not resolvable. " +
       "Use another available document route or configure the host's installed module path.");
}

const {
  Document, Packer, Paragraph, TextRun, Header, Footer, PageNumber,
  AlignmentType, LevelFormat, BorderStyle
} = D;

const env = (name, fallback) =>
  process.env[`DOCX_${name}`] || process.env[`CHEATSHEET_${name}`] ||
  process.env[`EXAM_SOLUTION_${name}`] || fallback;
const title = env('TITLE', path.basename(outputPath, path.extname(outputPath)));
const headerText = env('HEADER', title);
const creator = env('CREATOR', 'build_template.js');
const description = env('DESCRIPTION', '');
const bodyFont = env('BODY_FONT', 'Calibri');

const children = partPaths.flatMap(partPath => {
  const exported = require(partPath);
  const blocks = typeof exported === 'function' ? exported() : exported;
  if (!Array.isArray(blocks)) {
    throw new TypeError(`Part module must export an array or function: ${partPath}`);
  }
  return blocks;
});

const doc = new Document({
  creator,
  title,
  description,
  styles: {
    default: { document: { run: { font: bodyFont, size: 21 } } },
    paragraphStyles: [
      {
        id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 34, bold: true, color: '1F3864', font: bodyFont },
        // outlineLevel is required or the heading will not appear in the TOC
        paragraph: { spacing: { before: 400, after: 200 }, outlineLevel: 0, keepNext: true }
      },
      {
        id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 27, bold: true, color: '2E5395', font: bodyFont },
        paragraph: { spacing: { before: 300, after: 140 }, outlineLevel: 1, keepNext: true }
      },
      {
        id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 23, bold: true, color: '404040', font: bodyFont },
        paragraph: { spacing: { before: 220, after: 100 }, outlineLevel: 2, keepNext: true }
      }
    ]
  },
  numbering: {
    config: [
      {
        reference: 'bullets',
        levels: [
          {
            level: 0, format: LevelFormat.BULLET, text: '•',
            alignment: AlignmentType.LEFT,
            style: { paragraph: { indent: { left: 400, hanging: 220 } } }
          },
          {
            level: 1, format: LevelFormat.BULLET, text: '◦',
            alignment: AlignmentType.LEFT,
            style: { paragraph: { indent: { left: 760, hanging: 220 } } }
          }
        ]
      },
      {
        reference: 'steps',
        levels: [
          {
            level: 0, format: LevelFormat.DECIMAL, text: '%1.',
            alignment: AlignmentType.LEFT, start: 1,
            style: { paragraph: { indent: { left: 440, hanging: 280 } } }
          }
        ]
      }
    ]
  },
  sections: [{
    properties: {
      // A4 is the default. For US Letter:
      // page: { size: { width: 12240, height: 15840 }, margin: {...} }
      page: { margin: { top: 1300, right: 1440, bottom: 1300, left: 1440 } }
    },
    headers: {
      default: new Header({
        children: [new Paragraph({
          alignment: AlignmentType.RIGHT,
          border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: 'C6CEDD' } },
          spacing: { after: 100 },
          children: [new TextRun({ text: headerText, size: 16, color: '8894A8', font: bodyFont })]
        })]
      })
    },
    footers: {
      default: new Footer({
        children: [new Paragraph({
          alignment: AlignmentType.CENTER,
          children: [new TextRun({
            children: [PageNumber.CURRENT], size: 17, color: '8894A8', font: bodyFont
          })]
        })]
      })
    },
    children
  }]
});

fs.mkdirSync(path.dirname(outputPath), { recursive: true });
const temporary = path.join(path.dirname(outputPath), `.${path.basename(outputPath)}.${process.pid}.tmp`);
Packer.toBuffer(doc)
  .then(buffer => {
    fs.writeFileSync(temporary, buffer);
    if (fs.existsSync(outputPath) && !overwrite) {
      throw new Error(`${outputPath} appeared while building; nothing was replaced.`);
    }
    fs.renameSync(temporary, outputPath);
    console.log(`written: ${outputPath} (${buffer.length} bytes)`);
  })
  .catch(err => {
    try { fs.unlinkSync(temporary); } catch (ignored) { /* nothing to clean up */ }
    console.error(err && err.stack ? err.stack : String(err));
    process.exitCode = 1;
  });
