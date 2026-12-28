import type { ResultStatus } from "../api/client";
import { label } from "../components/Value";
import { SITES, words } from "../kinds/kind";
import { duration, moment, STATUSES } from "../kinds/runs";
import { escaped } from "./download";
import { DEMO, verdict, type FinishedLaunch } from "./finished";
import type { LaunchResult } from "./launch";
import { count } from "./schedule";

const COLORS: Record<ResultStatus, string> = {
  passed: "#00702c",
  known_defect: "#a35f00",
  skipped: "#6b655e",
  broken: "#b80f2e",
  failed: "#b80f2e",
};

const STYLE = `
:root { color-scheme: light; }
body { background: #fdfbf7; color: #1d1a17; font: 15px/1.5 system-ui, sans-serif; margin: 0 auto; max-width: 68rem; padding: 2.5rem 1.5rem; }
h1 { font-size: 1.75rem; line-height: 1.2; margin: 0 0 .25rem; }
h2 { font-size: 1.2rem; margin: 2.5rem 0 .5rem; }
h3 { font-size: 1rem; margin: 0; }
.quiet { color: #5f5952; }
.facts { display: grid; gap: .75rem 2rem; grid-template-columns: repeat(auto-fit, minmax(9rem, 1fr)); margin: 1.5rem 0; }
.facts div { border-top: 1px solid #d9d3c8; padding-top: .5rem; }
dt { color: #5f5952; font-size: .875rem; } dd { margin: 0; }
.counts dd { font-size: 1.75rem; font-variant-numeric: tabular-nums; font-weight: 600; }
.bar { display: flex; gap: 2px; height: 10px; } .bar span { flex-basis: 0; }
.failure { border-top: 1px solid #d9d3c8; padding: 1rem 0; break-inside: avoid; }
pre, code { font-family: ui-monospace, monospace; font-size: .8125rem; overflow-wrap: anywhere; white-space: pre-wrap; }
pre { background: #f1ece1; border-radius: 3px; padding: .75rem; }
table { border-collapse: collapse; width: 100%; } th { text-align: left; border-bottom: 1px solid #1d1a17; }
td { border-bottom: 1px solid #d9d3c8; vertical-align: top; } th, td { padding: .4rem .75rem .4rem 0; }
td:last-child, th:last-child { padding-right: 0; text-align: right; white-space: nowrap; }
@media print { body { background: none; padding: 0; } tr { break-inside: avoid; } }
`;

function status(result: LaunchResult): string {
  const text = words(result.status) + (result.tries > 1 ? `, tried ${result.tries} times` : "");
  return `<strong style="color:${COLORS[result.status]}">${escaped(text)}</strong>`;
}

function fact(name: string, value: string): string {
  return `<div><dt>${escaped(name)}</dt><dd>${escaped(value)}</dd></div>`;
}

function failure(result: LaunchResult): string {
  const ids = [result.case_id, result.bug_id].filter((id) => typeof id === "string");
  const steps = (result.steps ?? []).map(
    (step) =>
      `<li>${escaped(step.name)}${step.status === "passed" ? "" : `: ${escaped(words(step.status).toLowerCase())}`}</li>`,
  );
  return `<div class="failure"><h3>${escaped(result.title)}</h3>
<p>${status(result)} <code>${escaped(ids.join(" "))}</code></p>
${result.message ? `<pre>${escaped(result.message)}</pre>` : ""}
${steps.length ? `<details><summary>Steps</summary><ol>${steps.join("")}</ol></details>` : ""}</div>`;
}

function row(result: LaunchResult): string {
  return `<tr><td><code>${escaped(result.case_id ?? "")}</code></td><td>${escaped(result.title)}</td><td>${escaped(words(result.record.content.page))}</td><td>${status(result)}</td><td>${escaped(duration(result.duration_ms))}</td></tr>`;
}

/** The launch as one light page without scripts, which also prints well. */
export function testReport(launch: FinishedLaunch): string {
  const { settings, slots, startedAt, length } = launch;
  const counts = count(slots);
  const results = slots
    .map(({ result }) => result)
    .sort((one, other) => STATUSES.indexOf(one.status) - STATUSES.indexOf(other.status));
  const attention = results.filter(({ status }) => status !== "passed" && status !== "skipped");
  const shown = STATUSES.toReversed().filter((status) => counts[status]);
  const name = `${label(settings.site, SITES)} on ${settings.environment}`;
  return `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>${escaped(`Test report: ${name}`)}</title><style>${STYLE}</style></head><body>
<h1>${escaped(name)}</h1>
<p class="quiet">${escaped(verdict(launch))}. ${DEMO}.</p>
<dl class="facts counts">${shown.map((status) => fact(words(status), String(counts[status]))).join("")}</dl>
<div class="bar" aria-hidden="true">${shown
    .map((status) => `<span style="background:${COLORS[status]};flex-grow:${counts[status]}"></span>`)
    .join("")}</div>
<dl class="facts">${[
    fact("Started", moment(startedAt.toISOString())),
    fact("Time", duration(length)),
    fact("Browser", words(settings.browser)),
    fact("Workers", String(launch.schedule.workers)),
    fact("Tests", String(slots.length)),
  ].join("")}</dl>
<pre>${escaped(launch.command)}</pre>
${attention.length ? `<h2>Failures and known defects</h2>${attention.map(failure).join("")}` : ""}
<h2>All tests</h2>
<table><thead><tr><th>Case</th><th>Test</th><th>Page</th><th>Result</th><th>Time</th></tr></thead>
<tbody>${results.map(row).join("")}</tbody></table>
</body></html>`;
}
