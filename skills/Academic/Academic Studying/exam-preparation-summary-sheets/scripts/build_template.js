/**
 * Optional Node/docx assembler for an exam-prep guide.
 *
 * Usage:
 *   node build_template.js output.docx part1.js [part2.js ...]
 *
 * Each part module exports either an array of docx blocks or a function that
 * returns such an array. The caller supplies the output path; no platform-
 * specific directory or AI host is assumed.
 */

const fs = require('fs');
const path = require('path');

let D;
try {
  D = require('docx');
} catch (err) {
  console.error(
    "The optional Node 'docx' package is not resolvable. " +
    "Use another available document route or configure the host's installed module path."
  );
  process.exit(2);
}

const {
  Document, Packer, Paragraph, TextRun, Header, Footer, PageNumber,
  AlignmentType, LevelFormat, BorderStyle
} = D;

const args = process.argv.slice(2);
if (args.length < 2) {
  console.error('Usage: node build_template.js output.docx part1.js [part2.js ...]');
  process.exit(2);
}

const outputPath = path.resolve(args[0]);
const partPaths = args.slice(1).map(p => path.resolve(p));
const title = process.env.CHEATSHEET_TITLE || 'Course — exam-prep guide';
const headerText = process.env.CHEATSHEET_HEADER || title;
const creator = process.env.CHEATSHEET_CREATOR || 'Exam-prep guide workflow';
const bodyFont = process.env.CHEATSHEET_BODY_FONT || 'Calibri';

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
  description: 'Course-grounded explanatory exam-prep guide',
  styles: {
    default: { document: { run: { font: bodyFont, size: 21 } } },
    paragraphStyles: [
      {
        id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 34, bold: true, color: '1F3864', font: bodyFont },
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
            level: 0, format: LevelFormat.BULLET, text: '\u2022',
            alignment: AlignmentType.LEFT,
            style: { paragraph: { indent: { left: 400, hanging: 220 } } }
          },
          {
            level: 1, format: LevelFormat.BULLET, text: '\u25E6',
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
    properties: { page: { margin: { top: 1300, right: 1440, bottom: 1300, left: 1440 } } },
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
Packer.toBuffer(doc)
  .then(buffer => {
    fs.writeFileSync(outputPath, buffer);
    console.log(`written: ${outputPath} (${buffer.length} bytes)`);
  })
  .catch(err => {
    console.error(err && err.stack ? err.stack : String(err));
    process.exitCode = 1;
  });
