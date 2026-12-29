import { label } from "../components/Value";
import { SITES } from "../kinds/kind";
import { duration, moment } from "../kinds/runs";
import { escaped } from "./download";
import {
  loadVerdict,
  measuredSteps,
  MOST_FAILED,
  MOST_SLOWER,
  type LoadLaunch,
  type MeasuredStep,
  type StepState,
} from "./loadRun";
import { CHART_STYLE, columns } from "./reportCharts";
import { fact, reportPage, table } from "./reportPage";
import { milliseconds, share } from "./responseTimes";

export const STATES: Record<StepState, string> = {
  held: "Held",
  slow: "Too slow",
  failing: "Failing",
  stopped: "Stopped",
};
const COLORS: Record<StepState, string> = {
  held: "#00702c",
  slow: "#a35f00",
  failing: "#b80f2e",
  stopped: "#6b655e",
};

const STYLE = `
.stairs { align-items: end; display: grid; gap: 2px; grid-auto-columns: minmax(0, 1fr); grid-auto-flow: column; list-style: none; margin: 1.5rem 0; padding: 0; }
.stairs li { background: #f1ece1; border-top: 4px solid var(--color); display: flex; flex-direction: column; padding: .5rem; }
.stairs strong { font-size: 1.375rem; line-height: 1.2; } .stairs span { font-size: .8125rem; }
.stairs li[data-breaks] { background: #1d1a17; color: #fdfbf7; }
.pair { display: grid; gap: 1rem 3rem; } @media (min-width: 44rem) { .pair { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
`;

/** The steps as stairs. The first one that did not hold stands out. */
function stairs(steps: MeasuredStep[]): string {
  const most = Math.max(...steps.map(({ visitors }) => visitors));
  const breaking = steps.findIndex(({ state }) => state === "slow" || state === "failing");
  const items = steps.map(({ visitors, state }, index) => {
    const height = 5 + (9 * visitors) / most;
    return `<li style="--color:${COLORS[state]};min-height:${height.toFixed(1)}rem"${index === breaking ? " data-breaks" : ""}><strong>${visitors}</strong><span>visitors</span><span>${STATES[state]}</span></li>`;
  });
  return `<ol class="stairs">${items.join("")}</ol>`;
}

/** Where the shop slows down or fails when more and more visitors come. */
export function stressReport(launch: LoadLaunch): Promise<string> {
  const { settings, startedAt, length } = launch;
  const steps = measuredSteps(launch);
  const chart = (
    caption: string,
    value: (step: MeasuredStep) => number,
    text: (step: MeasuredStep) => string,
  ) =>
    columns(
      caption,
      steps.map((step) => ({
        label: String(step.visitors),
        value: value(step),
        text: text(step),
        title: `${step.visitors} visitors: ${text(step)}`,
        color: COLORS[step.state],
      })),
    );
  const rows = steps.map((step) => [
    String(step.visitors),
    escaped(STATES[step.state]),
    String(step.requests),
    `${step.failures} (${share(step)})`,
    step.perSecond.toFixed(1),
    milliseconds(step.median),
    milliseconds(step.percentile95),
  ]);
  const body = `${stairs(steps)}
<p class="note">A step does not hold when more than ${100 * MOST_FAILED}% of its requests fail, or when its 95% response time is more than ${MOST_SLOWER} times that of the first step. This is the rule of this report: no limit has been agreed.</p>
<dl class="facts">${[
    fact("Started", moment(startedAt.toISOString())),
    fact("Time", duration(length)),
    fact("Each step", `${settings.load.seconds} s`),
    fact("Request", "GET /products/search"),
  ].join("")}</dl>
<div class="pair">${chart(
    "95% response time by visitors",
    ({ percentile95 }) => percentile95,
    ({ percentile95 }) => milliseconds(percentile95),
  )}${chart("Failed requests by visitors", (step) => step.failures / Math.max(1, step.requests), share)}</div>
<h2>Every step</h2>
${table("Every step", ["Visitors", "Result", "Requests", "Failed", "Per second", "Median", "95% within"], rows, true)}
<h2>Command</h2>
<pre>${escaped(launch.command)}</pre>`;
  return reportPage({
    kind: "Stress report",
    name: `${label(settings.site, SITES)} on ${settings.environment}`,
    verdict: loadVerdict(launch),
    style: CHART_STYLE + STYLE,
    body,
  });
}
