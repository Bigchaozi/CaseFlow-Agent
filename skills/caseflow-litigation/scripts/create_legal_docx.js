import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  AlignmentType,
  Document,
  Footer,
  Header,
  LineRuleType,
  Packer,
  PageNumber,
  Paragraph,
  TextRun,
} from "docx";

const outputPath = process.argv[2];
if (!outputPath) {
  throw new Error("Usage: node create_legal_docx.js /absolute/path/output.docx");
}

const scriptDir = path.dirname(fileURLToPath(import.meta.url));
const style = JSON.parse(fs.readFileSync(path.join(scriptDir, "legal_style.json"), "utf8"));
const contentPath = process.env.CASEFLOW_CONTENT
  ? path.resolve(process.env.CASEFLOW_CONTENT)
  : path.join(scriptDir, "sample_content.json");
const content = JSON.parse(fs.readFileSync(contentPath, "utf8"));

const requireText = (value, field) => {
  if (typeof value !== "string" || value.trim() === "") {
    throw new Error(`Missing required text field: ${field}`);
  }
  return value;
};

requireText(content.documentTitle, "documentTitle");
requireText(content.header, "header");
requireText(content.intro, "intro");
if (!Array.isArray(content.parties) || !Array.isArray(content.sections)) {
  throw new Error("parties and sections must be arrays");
}
if (!content.closing || !Array.isArray(content.closing.attachments)) {
  throw new Error("closing and closing.attachments are required");
}

const font = style.font;
const body = style.body;
const spacing = ({ before, after, line, lineRule }) => ({
  ...(before === undefined ? {} : { before }),
  ...(after === undefined ? {} : { after }),
  ...(line === undefined ? {} : { line }),
  ...(lineRule === undefined ? {} : { lineRule: LineRuleType.AUTO }),
});

const run = (text, options = {}) =>
  new TextRun({
    text,
    font,
    size: options.size ?? body.fontSize,
    ...(options.bold === undefined ? {} : { bold: options.bold }),
    ...(options.color === undefined ? {} : { color: options.color }),
  });

const para = (children, options = {}) =>
  new Paragraph({
    ...options,
    children: Array.isArray(children) ? children : [children],
  });

const bodyPara = (text, options = {}) =>
  para(run(requireText(text, "body paragraph")), {
    alignment: AlignmentType.JUSTIFIED,
    spacing: spacing({
      after: body.spacingAfter,
      line: body.line,
      lineRule: body.lineRule,
    }),
    indent: { firstLine: options.firstLine ?? body.firstLine },
  });

const heading1 = (text) =>
  para(run(requireText(text, "heading1"), {
    size: style.heading1.fontSize,
    bold: style.heading1.bold,
  }), {
    alignment: AlignmentType.JUSTIFIED,
    keepNext: style.heading1.keepNext,
    spacing: spacing({
      before: style.heading1.spacingBefore,
      after: style.heading1.spacingAfter,
      line: style.heading1.line,
      lineRule: style.heading1.lineRule,
    }),
  });

const heading2 = (text) =>
  para(run(requireText(text, "heading2"), {
    size: style.heading2.fontSize,
    bold: style.heading2.bold,
  }), {
    alignment: AlignmentType.JUSTIFIED,
    keepNext: style.heading2.keepNext,
    spacing: spacing({
      before: style.heading2.spacingBefore,
      after: style.heading2.spacingAfter,
      line: style.heading2.line,
      lineRule: style.heading2.lineRule,
    }),
  });

const children = [
  para(run(content.documentTitle, {
    size: style.title.fontSize,
    bold: style.title.bold,
  }), {
    alignment: AlignmentType.CENTER,
    spacing: { after: style.title.spacingAfter },
  }),
];

if (style.title.blankParagraphAfter) {
  children.push(para([], {
    alignment: AlignmentType.CENTER,
    spacing: { after: style.title.spacingAfter },
  }));
}

for (const [index, party] of content.parties.entries()) {
  const label = requireText(party.label, `parties[${index}].label`);
  const text = requireText(party.text, `parties[${index}].text`);
  children.push(para([
    run(label, { size: style.party.fontSize, bold: style.party.labelBold }),
    run(text, { size: style.party.fontSize, bold: style.party.textBold }),
  ], {
    alignment: AlignmentType.JUSTIFIED,
    spacing: spacing({
      after: body.spacingAfter,
      line: body.line,
      lineRule: body.lineRule,
    }),
    indent: { firstLine: body.firstLine },
  }));
}

children.push(bodyPara(content.intro));

for (const [sectionIndex, section] of content.sections.entries()) {
  children.push(heading1(section.heading));
  for (const paragraph of section.paragraphs ?? []) {
    children.push(bodyPara(paragraph));
  }
  for (const [subsectionIndex, subsection] of (section.subsections ?? []).entries()) {
    if (!subsection || typeof subsection !== "object") {
      throw new Error(`Invalid sections[${sectionIndex}].subsections[${subsectionIndex}]`);
    }
    children.push(heading2(subsection.heading));
    for (const paragraph of subsection.paragraphs ?? []) {
      children.push(bodyPara(paragraph));
    }
  }
}

const closingContent = content.closing;
const closingStyle = style.closing;
children.push(para(run("此致", { size: closingStyle.salutation.fontSize }), {
  alignment: AlignmentType.JUSTIFIED,
  spacing: {
    before: closingStyle.salutation.spacingBefore,
    after: closingStyle.salutation.spacingAfter,
  },
  indent: { firstLine: 0 },
}));
children.push(para(run(requireText(closingContent.court, "closing.court"), {
  size: closingStyle.court.fontSize,
}), {
  alignment: AlignmentType.JUSTIFIED,
  spacing: spacing({
    after: closingStyle.court.spacingAfter,
    line: closingStyle.court.line,
    lineRule: closingStyle.court.lineRule,
  }),
  indent: { firstLine: closingStyle.court.firstLine },
}));
children.push(para(run(requireText(closingContent.signature, "closing.signature"), {
  size: closingStyle.signature.fontSize,
}), {
  alignment: AlignmentType.RIGHT,
  spacing: {
    before: closingStyle.signature.spacingBefore,
    after: closingStyle.signature.spacingAfter,
  },
}));
children.push(para(run(requireText(closingContent.date, "closing.date"), {
  size: closingStyle.date.fontSize,
}), {
  alignment: AlignmentType.RIGHT,
  spacing: spacing({
    after: closingStyle.date.spacingAfter,
    line: closingStyle.date.line,
    lineRule: closingStyle.date.lineRule,
  }),
}));
children.push(para(run("附：", { size: closingStyle.attachmentLabel.fontSize }), {
  alignment: AlignmentType.JUSTIFIED,
  spacing: {
    before: closingStyle.attachmentLabel.spacingBefore,
    after: closingStyle.attachmentLabel.spacingAfter,
  },
  indent: { firstLine: 0 },
}));

closingContent.attachments.forEach((attachment, index) => {
  const text = requireText(attachment, `closing.attachments[${index}]`);
  children.push(para(run(`${index + 1}. ${text}`, {
    size: closingStyle.attachments.fontSize,
  }), {
    alignment: AlignmentType.JUSTIFIED,
    spacing: spacing({
      after: closingStyle.attachments.spacingAfter,
      line: closingStyle.attachments.line,
      lineRule: closingStyle.attachments.lineRule,
    }),
    indent: { firstLine: closingStyle.attachments.firstLine },
  }));
});

const doc = new Document({
  creator: "CaseFlow Agent",
  title: content.documentTitle.replaceAll(" ", ""),
  description: "CaseFlow legal document generated with the fixed pleading style",
  features: { updateFields: false },
  styles: {
    default: {
      document: {
        run: { font, size: body.fontSize },
        paragraph: { alignment: AlignmentType.JUSTIFIED },
      },
    },
  },
  sections: [{
    properties: {
      page: {
        size: {
          width: style.page.width,
          height: style.page.height,
        },
        margin: style.page.margin,
      },
      column: style.page.column,
      grid: {
        ...style.page.grid,
        charSpace: String(style.page.grid.charSpace),
      },
    },
    headers: {
      default: new Header({
        children: [para(run(content.header, {
          size: style.header.fontSize,
          color: style.header.color,
        }), {
          alignment: AlignmentType.CENTER,
          spacing: { after: style.header.spacingAfter },
        })],
      }),
    },
    footers: {
      default: new Footer({
        children: [para(new TextRun({
          font,
          size: style.footer.fontSize,
          children: [PageNumber.CURRENT],
        }), {
          alignment: AlignmentType.CENTER,
          spacing: { after: style.footer.spacingAfter },
        })],
      }),
    },
    children,
  }],
});

fs.writeFileSync(outputPath, await Packer.toBuffer(doc));
