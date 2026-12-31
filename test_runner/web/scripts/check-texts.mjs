// Stops the build when a component holds a text of its own, because no other language could show it.
// Texts belong in `src/language/en`. The types already see to it that every language has them all.
import { readdirSync, readFileSync } from "node:fs";

import ts from "typescript";

/** Not shown on the website, or in English in every language. */
const ALLOWED_FILES = [
  "src/language/",
  "src/theme/",
  "src/api/schema.ts",
  // The names of services and of their MCP servers.
  "src/company/services.ts",
  // The names of classes in the code.
  "src/dashboard/design/shapes.ts",
  // The reports to download are always in English, and so are made-up errors of tools.
  "src/launcher/accessibilityReport.ts",
  "src/launcher/allureReport.ts",
  "src/launcher/axeRules.ts",
  "src/launcher/findings.ts",
  "src/launcher/launch.ts",
  "src/launcher/loadReport.ts",
  "src/launcher/reportCharts.ts",
  "src/launcher/reportPage.ts",
  "src/launcher/stressReport.ts",
  "src/launcher/testReport.ts",
];

/** Names, which are the same in every language. */
const NAMES = new Set([
  "Adom Technology",
  "Anthropic Claude",
  "Claude API",
  "Claude Code",
  "Codex",
  "Gemini API",
  "GitHub",
  "Google Gemini",
  "LinkedIn",
  "Mistral",
  "Mistral API",
  "NVIDIA",
  "NVIDIA NIM API",
  "Ollama",
  "Ollama API",
  "OpenAI",
  "OpenAI API",
  "OpenRouter",
  "OpenRouter API",
  "Test Runner",
  "Test Runner MCP",
  "Tomer Test Runner",
  // How pytest numbers its parallel nodes.
  "gw",
]);

/** Mistakes in the code, which only developers can meet. */
const FOR_DEVELOPERS = new Set(["The page has no root element", "There are no skills"]);

/** Attributes and fields that people see or hear. */
const SHOWN =
  /^(label|title|text|name|note|intro|description|placeholder|tooltip|heading|alt|content|actionLabel|aria-label|aria-valuetext|aria-description|aria-roledescription)$/;
const WORD = /\p{L}{2,}/u;
/** A sentence, wherever it stands: a capital, and a space after a word. */
const SENTENCE = /^\p{Lu}\p{L}*[’',]? .*\p{Ll}/u;

/** Operators whose result can be the text itself. A comparison only looks at it. */
const JOINING = new Set([
  ts.SyntaxKind.AmpersandAmpersandToken,
  ts.SyntaxKind.BarBarToken,
  ts.SyntaxKind.QuestionQuestionToken,
  ts.SyntaxKind.PlusToken,
]);

/** The nearest attribute or field around a text, without leaving its expression. */
function placeOf(node) {
  for (let at = node.parent; at; at = at.parent) {
    if (ts.isJsxAttribute(at) || ts.isPropertyAssignment(at)) return at.name.getText();
    const isPartOfText =
      ts.isJsxExpression(at) ||
      ts.isConditionalExpression(at) ||
      ts.isTemplateExpression(at) ||
      ts.isTemplateSpan(at) ||
      ts.isParenthesizedExpression(at) ||
      (ts.isBinaryExpression(at) && JOINING.has(at.operatorToken.kind));
    if (ts.isJsxElement(at) || ts.isJsxFragment(at)) return "a child";
    if (!isPartOfText) return "";
  }
  return "";
}

/** The fixed parts of a text, which can hold values in between. */
function textOf(node) {
  if (ts.isJsxText(node)) return node.text.trim();
  if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) return node.text;
  if (!ts.isTemplateExpression(node)) return "";
  return [node.head, ...node.templateSpans.map(({ literal }) => literal)]
    .map(({ text }) => text)
    .join("…");
}

function isStray(node, text) {
  if (!WORD.test(text) || NAMES.has(text) || FOR_DEVELOPERS.has(text)) return false;
  if (ts.isImportDeclaration(node.parent)) return false;
  if (ts.isJsxText(node) || SENTENCE.test(text)) return true;
  const place = placeOf(node);
  // A field in lower case is a key, such as `name: "cases"`. An attribute is always shown.
  return place === "a child" || (SHOWN.test(place) && /^\p{Lu}|\s|\p{Script=Hebrew}/u.test(text));
}

const problems = [];
for (const file of readdirSync("src", { recursive: true })) {
  if (!/\.tsx?$/.test(file)) continue;
  const name = `src/${file.replaceAll("\\", "/")}`;
  if (ALLOWED_FILES.some((allowed) => name.startsWith(allowed))) continue;
  const source = ts.createSourceFile(name, readFileSync(name, "utf8"), ts.ScriptTarget.Latest, true);
  const visit = (node) => {
    const text = textOf(node);
    if (text && isStray(node, text)) {
      const { line } = source.getLineAndCharacterOfPosition(node.getStart());
      problems.push(`${name}:${line + 1}: ${text.replace(/\s+/g, " ")}`);
      return;
    }
    ts.forEachChild(node, visit);
  };
  visit(source);
}

if (problems.length > 0) {
  console.error(`These texts belong in src/language:\n${problems.join("\n")}`);
  process.exit(1);
}
