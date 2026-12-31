import { nameOf, words } from "../kinds/kind";
import { counted } from "../language/en/common";
import { ENGLISH } from "../language/languages";
import type { Impact } from "./axeRules";
import { escaped } from "./download";
import { findings, IMPACTS, pageOf, type Findings, type Problem } from "./findings";
import type { FinishedLaunch } from "./finished";
import type { LaunchResult } from "./launch";
import { fact, reportPage, table } from "./reportPage";

/** Reports are always in English. */
const { format } = ENGLISH;

const NAMES: Record<Impact, string> = {
  critical: "Critical",
  serious: "Serious",
  unknown: "Not rated",
};

const STYLE = `
.impact { align-items: center; display: inline-flex; font-weight: 600; gap: .4rem; }
.impact::before { background: #6b655e; content: ""; height: .7rem; width: .7rem; }
.impact.critical::before { background: #b80f2e; border-radius: 50%; }
.impact.serious::before { background: #a35f00; transform: rotate(45deg) scale(.85); }
.problems { border-top: 1px solid #1d1a17; list-style: none; margin: 0; padding: 0; }
.problems > li { border-bottom: 1px solid #d9d3c8; break-inside: avoid; display: grid; gap: .5rem 2rem; padding: 1.25rem 0; }
@media (min-width: 44rem) { .problems > li { grid-template-columns: 9rem minmax(0, 1fr); } }
.problems p { margin: .25rem 0; }
.problems dl { display: grid; gap: .15rem 1rem; grid-template-columns: 6rem minmax(0, 1fr); margin: .75rem 0 0; }
`;

function impact(value: Impact): string {
  return `<span class="impact ${value}">${NAMES[value]}</span>`;
}

function bugLink({ bug }: Problem): string {
  if (!bug) return "<strong>New</strong>, not reported yet";
  const address = `${window.location.origin}/bugs/${encodeURIComponent(bug.id)}`;
  return `Known: <a href="${escaped(address)}">${escaped(bug.id)}</a>, ${escaped(bug.content.title)}`;
}

function problem(found: Problem): string {
  const { rule, pages, elements } = found;
  const details = [
    ["Fix", escaped(rule.fix)],
    ["Pages", escaped([...pages].sort().join(", "))],
    ["Status", bugLink(found)],
    ...(elements.size
      ? [["Elements", [...elements].map((one) => `<code>${escaped(one)}</code>`).join("<br>")]]
      : []),
    ...(rule.page
      ? [["WCAG 2.2", `<a href="${escaped(rule.page)}">${escaped(rule.criterion)}</a>`]]
      : []),
    ["axe rule", `<code>${escaped(rule.id)}</code>`],
  ];
  return `<li><div>${impact(rule.impact)}</div><div><h3>${escaped(rule.title)}</h3>
<p>${escaped(rule.affects)}</p>
<dl>${details.map(([name, value]) => `<dt>${name}</dt><dd>${value}</dd>`).join("")}</dl></div></li>`;
}

function byPage({ scans, problems }: Findings, impacts: Impact[]): string {
  const pages = [...new Set(scans.map(pageOf))].sort();
  const rows = pages.map((page) => {
    const own = problems.filter((found) => found.pages.has(page));
    const cells = impacts.map((value) =>
      String(own.filter(({ rule }) => rule.impact === value).length),
    );
    return [escaped(page), ...cells];
  });
  return table("Problems by page", ["Page", ...impacts.map((value) => NAMES[value])], rows, true);
}

function other(result: LaunchResult): string {
  return `<h3>${escaped(result.title)}</h3><p>${escaped(words(result.status))} on the page ${escaped(pageOf(result))}</p>
<pre>${escaped(result.message || "The test gave no reason.")}</pre>`;
}

function verdict({ scans, problems }: Findings, isStopped: boolean): string {
  const found = problems.length ? `${counted(problems.length, "problem")} found` : "No problem found";
  return `${found} in ${counted(scans.length, "scan")}${isStopped ? ", before the launch was stopped" : ""}`;
}

/** What the accessibility scans of a launch found, for the people who will fix it. */
export function accessibilityReport(launch: FinishedLaunch): Promise<string> {
  const { settings, slots, schedule, startedAt } = launch;
  const found = findings(launch);
  const { scans, problems, unexplained } = found;
  const of = (value: Impact) => problems.filter(({ rule }) => rule.impact === value).length;
  const impacts = IMPACTS.filter((value) => value !== "unknown" || of(value) > 0);
  const known = problems.filter(({ bug }) => bug).length;
  const body = `<dl class="facts counts">${[
    ...impacts.map((value) => fact(NAMES[value], String(of(value)))),
    fact("Known", String(known)),
    fact("New", String(problems.length - known)),
  ].join("")}</dl>
<dl class="facts">${[
    fact("Started", format.moment(startedAt.toISOString())),
    fact("Browser", words(settings.browser)),
    fact("Scans", String(scans.length)),
    fact("Standard", "WCAG 2.2, levels A and AA"),
  ].join("")}</dl>
<h2>Problems by page</h2>
<p class="quiet note">A problem on several pages counts on each of them.</p>
${byPage(found, impacts)}
<h2>Problems, worst first</h2>
${
  problems.length
    ? `<p class="quiet note">Known problems are open bugs. The tests accept them, so a scan can pass and still have some.</p>
<ul class="problems">${problems.map(problem).join("")}</ul>`
    : "<p>The scans found no serious or critical problem.</p>"
}
${unexplained.length ? `<h2>Scans that failed for another reason</h2>${unexplained.map(other).join("")}` : ""}
<h2>What a scan cannot find</h2>
<p class="note">A scan finds only part of all problems. A person still has to check that everything works with the keyboard in a sensible order, that names and alternative texts make sense, that a screen reader announces changes, and that the page can be used at 400% zoom.</p>
<h2>Command</h2>
<pre>${escaped(launch.command)}</pre>`;
  return reportPage({
    kind: "Accessibility report",
    name: `${nameOf(settings.site)} on ${settings.environment}`,
    verdict: verdict(found, slots.length < schedule.slots.length),
    style: STYLE,
    body,
  });
}
