/**
 * docx_helpers.js — optional building blocks for study documents: exam-prep guides
 * and past-exam model solutions. The same copy ships with
 * exam-preparation-summary-sheets and past-exam-solutions; keep both identical.
 *
 * Usage:
 *   const H = require('./docx_helpers');
 *   const children = [ H.h1("Chapter"), H.p("Prose."), ...H.code(["line 1"]), ... ];
 *
 * Every helper returns a docx Paragraph or Table, except code() and callout(),
 * which return ARRAYS of paragraphs — spread them with `...`.
 *
 * Text arguments accept either a plain string or an array of run objects:
 *   H.p([{ t: "normal " }, { t: "bold", b: true }, { t: " code", mono: true }])
 *   Run fields: t (text), b (bold), i (italic), mono (monospace), color (hex).
 *
 * Fonts: DOCX_MONO_FONT and DOCX_BODY_FONT override the defaults (the older names
 * CHEATSHEET_* and EXAM_SOLUTION_* still work).
 *
 * Requires the `docx` npm package to be available in the current Node runtime.
 * This helper is optional; the skill may use another document-generation route.
 */

const {
  Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell,
  WidthType, ShadingType, BorderStyle, PageBreak
} = require('docx');

const CONTENT_W = 9026;          // A4 minus 1" margins each side
const env = (name, fallback) =>
  process.env[`DOCX_${name}`] || process.env[`CHEATSHEET_${name}`] ||
  process.env[`EXAM_SOLUTION_${name}`] || fallback;
const MONO = env("MONO_FONT", "Consolas");
const BODY = env("BODY_FONT", "Calibri");

const NOBORDER = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const THIN = (c) => ({ style: BorderStyle.SINGLE, size: 4, color: c || "BFBFBF" });

/* --- list instances: every new numbered list starts at 1 --- */
let listInstance = 0;
let lastWasNumbered = false;
function breakList() { lastWasNumbered = false; }
function currentListInstance() {
  if (!lastWasNumbered) { listInstance += 1; lastWasNumbered = true; }
  return listInstance;
}

/* ---------- text helpers ---------- */

function h1(text) {
  breakList();
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    spacing: { before: 400, after: 200 },
    keepNext: true,
    children: [new TextRun({ text, bold: true, size: 34, color: "1F3864", font: BODY })]
  });
}

function h2(text) {
  breakList();
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    spacing: { before: 300, after: 140 },
    keepNext: true,
    children: [new TextRun({ text, bold: true, size: 27, color: "2E5395", font: BODY })]
  });
}

function h3(text) {
  breakList();
  return new Paragraph({
    heading: HeadingLevel.HEADING_3,
    spacing: { before: 220, after: 100 },
    keepNext: true,
    children: [new TextRun({ text, bold: true, size: 23, color: "404040", font: BODY })]
  });
}

// Rich paragraph: accepts a string or array of {t, b, i, mono, color}
function p(content, opts = {}) {
  breakList();
  const runs = (typeof content === 'string' ? [{ t: content }] : content).map(r =>
    new TextRun({
      text: r.t,
      bold: !!r.b,
      italics: !!r.i,
      font: r.mono ? MONO : BODY,
      size: r.mono ? 19 : (opts.size || 21),
      color: r.color || (opts.color || "000000")
    })
  );
  return new Paragraph({
    spacing: { after: opts.after === undefined ? 120 : opts.after, line: 276 },
    alignment: opts.align,
    indent: opts.indent,
    children: runs
  });
}

function bullet(content, level = 0) {
  breakList();
  const runs = (typeof content === 'string' ? [{ t: content }] : content).map(r =>
    new TextRun({
      text: r.t, bold: !!r.b, italics: !!r.i,
      font: r.mono ? MONO : BODY, size: r.mono ? 19 : 21, color: r.color || "000000"
    })
  );
  return new Paragraph({
    numbering: { reference: "bullets", level },
    spacing: { after: 60, line: 276 },
    children: runs
  });
}

function numbered(content, level = 0) {
  const runs = (typeof content === 'string' ? [{ t: content }] : content).map(r =>
    new TextRun({
      text: r.t, bold: !!r.b, italics: !!r.i,
      font: r.mono ? MONO : BODY, size: r.mono ? 19 : 21, color: r.color || "000000"
    })
  );
  return new Paragraph({
    numbering: { reference: "steps", level, instance: currentListInstance() },
    spacing: { after: 70, line: 276 },
    children: runs
  });
}

/* ---------- code / diagram block ---------- */

function code(lines, opts = {}) {
  breakList();
  const arr = Array.isArray(lines) ? lines : lines.split("\n");
  const bg = opts.bg || "F2F4F8";
  return arr.map((ln, i) => new Paragraph({
    spacing: { before: i === 0 ? 100 : 0, after: i === arr.length - 1 ? 140 : 0, line: 230 },
    keepLines: true,
    keepNext: i < arr.length - 1,
    shading: { type: ShadingType.CLEAR, fill: bg, color: "auto" },
    indent: { left: 170, right: 170 },
    border: {
      left: { style: BorderStyle.SINGLE, size: 12, color: opts.bar || "9DB2D0" },
      top: i === 0 ? THIN("D6DCE5") : NOBORDER,
      bottom: i === arr.length - 1 ? THIN("D6DCE5") : NOBORDER,
      right: THIN("D6DCE5")
    },
    children: [new TextRun({ text: ln || " ", font: MONO, size: 18, color: "1A1A1A" })]
  }));
}

/* ---------- callout box ---------- */

function callout(title, bodyLines, kind = "tip") {
  breakList();
  const palette = {
    tip:    { fill: "E8F1E8", bar: "6A9B62", label: "2C5A28" },
    warn:   { fill: "FDF1E6", bar: "D08A3E", label: "8A4F13" },
    exam:   { fill: "EAF0F9", bar: "3E6FB0", label: "1F3864" },
    key:    { fill: "F6ECF6", bar: "8C5A94", label: "5A2E62" }
  }[kind];

  const rows = [];
  rows.push(new Paragraph({
    spacing: { before: 130, after: 40, line: 260 },
    keepNext: true,
    shading: { type: ShadingType.CLEAR, fill: palette.fill, color: "auto" },
    indent: { left: 170, right: 170 },
    border: {
      left: { style: BorderStyle.SINGLE, size: 16, color: palette.bar },
      top: THIN(palette.bar), right: THIN(palette.bar), bottom: NOBORDER
    },
    children: [new TextRun({ text: title, bold: true, size: 21, color: palette.label, font: BODY })]
  }));

  const arr = Array.isArray(bodyLines) ? bodyLines : [bodyLines];
  arr.forEach((ln, i) => {
    const runs = (typeof ln === 'string' ? [{ t: ln }] : ln).map(r =>
      new TextRun({
        text: r.t, bold: !!r.b, italics: !!r.i,
        font: r.mono ? MONO : BODY, size: r.mono ? 18 : 20, color: "1A1A1A"
      })
    );
    rows.push(new Paragraph({
      spacing: { after: i === arr.length - 1 ? 150 : 60, line: 260 },
      keepLines: true,
      keepNext: i < arr.length - 1,
      shading: { type: ShadingType.CLEAR, fill: palette.fill, color: "auto" },
      indent: { left: 170, right: 170 },
      border: {
        left: { style: BorderStyle.SINGLE, size: 16, color: palette.bar },
        top: NOBORDER, right: THIN(palette.bar),
        bottom: i === arr.length - 1 ? THIN(palette.bar) : NOBORDER
      },
      children: runs
    }));
  });
  return rows;
}

/* ---------- table ---------- */

function cellPara(content, opts = {}) {
  const runs = (typeof content === 'string' ? [{ t: content }] : content).map(r =>
    new TextRun({
      text: r.t,
      bold: r.b !== undefined ? r.b : !!opts.bold,
      italics: !!r.i,
      font: r.mono || opts.mono ? MONO : BODY,
      size: (r.mono || opts.mono) ? 17 : 19,
      color: r.color || opts.color || "000000"
    })
  );
  return new Paragraph({ spacing: { before: 50, after: 50, line: 250 }, children: runs });
}

function table(headers, rows, widths, opts = {}) {
  breakList();
  const total = widths.reduce((a, b) => a + b, 0);
  const scale = CONTENT_W / total;
  const w = widths.map(x => Math.round(x * scale));
  // fix rounding
  w[w.length - 1] += CONTENT_W - w.reduce((a, b) => a + b, 0);

  const headRow = new TableRow({
    tableHeader: true,
    cantSplit: true,
    children: headers.map((h, i) => new TableCell({
      width: { size: w[i], type: WidthType.DXA },
      shading: { type: ShadingType.CLEAR, fill: opts.headFill || "DCE4F2", color: "auto" },
      margins: { top: 60, bottom: 60, left: 110, right: 110 },
      children: [cellPara(h, { bold: true, color: "1F3864" })]
    }))
  });

  const bodyRows = rows.map((r, ri) => new TableRow({
    cantSplit: true,
    children: r.map((c, i) => new TableCell({
      width: { size: w[i], type: WidthType.DXA },
      shading: { type: ShadingType.CLEAR, fill: ri % 2 ? "F7F9FC" : "FFFFFF", color: "auto" },
      margins: { top: 60, bottom: 60, left: 110, right: 110 },
      children: [cellPara(c, { mono: opts.mono })]
    }))
  }));

  return new Table({
    columnWidths: w,
    width: { size: CONTENT_W, type: WidthType.DXA },
    borders: {
      top: THIN(), bottom: THIN(), left: THIN(), right: THIN(),
      insideHorizontal: THIN("D6DCE5"), insideVertical: THIN("D6DCE5")
    },
    rows: [headRow, ...bodyRows]
  });
}

function spacer(after = 160) {
  breakList();
  return new Paragraph({ spacing: { after }, children: [new TextRun({ text: "" })] });
}

function pageBreak() {
  breakList();
  return new Paragraph({ children: [new PageBreak()] });
}

function rule() {
  breakList();
  return new Paragraph({
    spacing: { before: 160, after: 160 },
    border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "C6CEDD" } },
    children: [new TextRun({ text: "" })]
  });
}

module.exports = {
  h1, h2, h3, p, bullet, numbered, code, callout, table, spacer, pageBreak, rule,
  CONTENT_W, MONO, BODY
};
