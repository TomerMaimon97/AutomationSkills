import type { ResultStatus } from "../api/client";
import { nameOf, words } from "../kinds/kind";
import { STATUSES } from "../kinds/runs";
import { ENGLISH } from "../language/languages";
import { escaped } from "./download";
import { verdict, type FinishedLaunch } from "./finished";
import type { LaunchResult } from "./launch";
import { fact, reportPage, table } from "./reportPage";
import { count } from "./schedule";

/** Reports are always in English. */
const { format } = ENGLISH;

const COLORS: Record<ResultStatus, string> = {
  passed: "#00702c",
  known_defect: "#a35f00",
  skipped: "#6b655e",
  broken: "#b80f2e",
  failed: "#b80f2e",
};

const STYLE = `
.bar { display: flex; gap: 2px; height: 10px; } .bar span { flex-basis: 0; }
.failure { border-top: 1px solid #d9d3c8; padding: 1rem 0; break-inside: avoid; }
`;

function status(result: LaunchResult): string {
  const text = words(result.status) + (result.tries > 1 ? `, tried ${result.tries} times` : "");
  return `<strong style="color:${COLORS[result.status]}">${escaped(text)}</strong>`;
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

function row(result: LaunchResult): string[] {
  return [
    `<code>${escaped(result.case_id ?? "")}</code>`,
    escaped(result.title),
    escaped(words(result.record.content.page)),
    status(result),
    escaped(format.duration(result.duration_ms)),
  ];
}

/** Every test of the launch and how it ended. */
export function testReport(launch: FinishedLaunch): Promise<string> {
  const { settings, slots, startedAt, length } = launch;
  const counts = count(slots);
  const results = slots
    .map(({ result }) => result)
    .sort((one, other) => STATUSES.indexOf(one.status) - STATUSES.indexOf(other.status));
  const attention = results.filter(({ status }) => status !== "passed" && status !== "skipped");
  const shown = STATUSES.toReversed().filter((status) => counts[status]);
  const body = `<dl class="facts counts">${shown.map((status) => fact(words(status), String(counts[status]))).join("")}</dl>
<div class="bar" aria-hidden="true">${shown
    .map((status) => `<span style="background:${COLORS[status]};flex-grow:${counts[status]}"></span>`)
    .join("")}</div>
<dl class="facts">${[
    fact("Started", format.moment(startedAt.toISOString())),
    fact("Time", format.duration(length)),
    fact("Browser", words(settings.browser)),
    fact("Nodes", String(launch.schedule.workers)),
    fact("Tests", String(slots.length)),
  ].join("")}</dl>
<pre>${escaped(launch.command)}</pre>
${attention.length ? `<h2>Failures and known defects</h2>${attention.map(failure).join("")}` : ""}
<h2>All tests</h2>
${table("All tests", ["Case", "Test", "Page", "Result", "Time"], results.map(row))}`;
  return reportPage({
    kind: "Test report",
    name: `${nameOf(settings.site)} on ${settings.environment}`,
    verdict: verdict(launch, ENGLISH),
    style: STYLE,
    body,
  });
}
