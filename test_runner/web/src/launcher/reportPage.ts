import { ENGLISH } from "../language/languages";
import { escaped } from "./download";

/** Reports are always in English. */
const { texts } = ENGLISH;

const LOGO = "/icon.svg";

const STYLE = `
:root { color-scheme: light; }
* { box-sizing: border-box; print-color-adjust: exact; -webkit-print-color-adjust: exact; }
body { background: #fdfbf7; color: #1d1a17; font: 15px/1.5 system-ui, sans-serif; margin: 0 auto; max-width: 68rem; overflow-wrap: break-word; padding: 2.5rem 1.5rem; }
.brand { align-items: center; border-bottom: 1px solid #1d1a17; display: flex; flex-wrap: wrap; gap: .25rem .75rem; margin-bottom: 2rem; padding-bottom: 1rem; }
.brand svg { display: block; height: 2rem; width: 2rem; } .brand strong { font-size: 1.0625rem; } .brand span { margin-left: auto; }
h1 { font-size: 1.75rem; line-height: 1.2; margin: 0 0 .25rem; }
h2 { font-size: 1.2rem; margin: 2.5rem 0 .5rem; }
h3 { font-size: 1rem; margin: 0; }
a { color: #8a3208; }
.quiet { color: #5f5952; }
.note { max-width: 44rem; }
.facts { display: grid; gap: .75rem 2rem; grid-template-columns: repeat(auto-fit, minmax(9rem, 1fr)); margin: 1.5rem 0; }
.facts div { border-top: 1px solid #d9d3c8; padding-top: .5rem; }
dt { color: #5f5952; font-size: .875rem; } dd { margin: 0; }
.counts dd { font-size: 1.75rem; font-weight: 600; }
pre, code { font-family: ui-monospace, monospace; font-size: .8125rem; overflow-wrap: anywhere; white-space: pre-wrap; }
pre { background: #f1ece1; border-radius: 3px; padding: .75rem; }
.wide { overflow-x: auto; }
table { border-collapse: collapse; font-variant-numeric: tabular-nums; width: 100%; } th { text-align: left; border-bottom: 1px solid #1d1a17; }
td { border-bottom: 1px solid #d9d3c8; vertical-align: top; } th, td { padding: .4rem .75rem .4rem 0; }
.numbers :is(th, td):not(:first-child), :is(th, td):last-child { text-align: right; white-space: nowrap; } :is(th, td):last-child { padding-right: 0; }
.numbers td:first-child { white-space: nowrap; }
@media print { body { background: none; padding: 0; } tr { break-inside: avoid; } h2 { break-after: avoid; } .wide { overflow: visible; } }
`;

export interface ReportContent {
  /** The kind of report, such as "Load report". */
  kind: string;
  /** What was tested, such as "Toolshop on preprod". */
  name: string;
  verdict: string;
  /** Rules that only this kind of report needs. */
  style: string;
  /** Finished HTML. Whoever makes it has escaped the texts in it. */
  body: string;
}

export function fact(name: string, value: string): string {
  return `<div><dt>${escaped(name)}</dt><dd>${escaped(value)}</dd></div>`;
}

/** A table that scrolls by itself when the screen is narrow, also with the keyboard. */
export function table(name: string, heads: string[], rows: string[][], hasNumbers = false): string {
  const cells = (tag: string, values: string[]) =>
    `<tr>${values.map((value) => `<${tag}>${value}</${tag}>`).join("")}</tr>`;
  return `<div class="wide" role="region" tabindex="0" aria-label="${escaped(name)}"><table${hasNumbers ? ' class="numbers"' : ""}>
<thead>${cells("th", heads.map(escaped))}</thead>
<tbody>${rows.map((row) => cells("td", row)).join("")}</tbody></table></div>`;
}

/** The logo of this website, placed in the report so that it also shows without a connection. */
async function logo(): Promise<string> {
  const answer = await fetch(LOGO).catch(() => undefined);
  const drawing = answer?.ok ? await answer.text() : "";
  if (!drawing.startsWith("<svg")) throw new Error("logo");
  return drawing.replace("<svg", '<svg aria-hidden="true"');
}

/** The page around every report of our own: one light page without scripts, which prints well. */
export async function reportPage(content: ReportContent): Promise<string> {
  const { kind, name, verdict, style, body } = content;
  return `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>${escaped(`${kind}: ${name}`)}</title><style>${STYLE}${style}</style></head><body>
<header class="brand">${await logo()}<strong>Test Runner</strong><span>${escaped(kind)}</span></header>
<main><h1>${escaped(name)}</h1>
<p class="quiet">${escaped(verdict)}. ${texts.launcher.demo}.</p>
${body}</main>
</body></html>`;
}
