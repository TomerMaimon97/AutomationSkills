import { label } from "../components/Value";
import { counted, SITES } from "../kinds/kind";
import { duration, moment } from "../kinds/runs";
import { escaped } from "./download";
import { loadVerdict, measure, type LoadLaunch, type LoadRequest } from "./loadRun";
import { CHART_STYLE, columns, MEDIAN, timeline, type Column } from "./reportCharts";
import { fact, reportPage, table } from "./reportPage";
import { milliseconds, roundTop, share, windows } from "./responseTimes";

const BINS = 10;

/** How many requests took how long. */
function distribution(requests: LoadRequest[]): Column[] {
  const width = roundTop(Math.max(1, ...requests.map(({ time }) => time))) / BINS;
  return Array.from({ length: BINS }, (_, bin) => {
    const from = bin * width;
    const to = from + width;
    const count = requests.filter(({ time }) => time > from && time <= to).length;
    return {
      label: String(Math.round(to)),
      value: count,
      text: count ? count.toLocaleString("en-GB") : "",
      title: `${counted(count, "request")} from ${Math.round(from)} to ${milliseconds(to)}`,
      color: MEDIAN,
    };
  });
}

/** Whether the shop stays fast and free of errors with its usual visitors. */
export function loadReport(launch: LoadLaunch): Promise<string> {
  const { settings, requests, length, startedAt } = launch;
  const total = measure(requests, length);
  const rows = windows(launch).map((part) => [
    `${part.start / 1000} to ${part.end / 1000} s`,
    String(part.requests),
    String(part.failures),
    milliseconds(part.median),
    milliseconds(part.percentile95),
  ]);
  const body = `<dl class="facts counts">${[
    fact("Requests", total.requests.toLocaleString("en-GB")),
    fact("Failed", total.failures.toLocaleString("en-GB")),
    fact("Per second", total.perSecond.toFixed(1)),
    fact("Median", milliseconds(total.median)),
    fact("95% within", milliseconds(total.percentile95)),
  ].join("")}</dl>
<dl class="facts">${[
    fact("Started", moment(startedAt.toISOString())),
    fact("Visitors", String(settings.load.visitors)),
    fact("Time", duration(length)),
    fact("Request", "GET /products/search"),
    fact("Failed share", share(total)),
  ].join("")}</dl>
<p class="quiet note">The test fails when any request fails. Response times are only shown, because no limit for them has been agreed.</p>
${timeline(launch)}
${columns("Requests by response time. Each bar ends at its number of milliseconds", distribution(requests))}
<h2>Figures over time</h2>
<p class="quiet note">Each request counts at the moment of its answer.</p>
${table("Figures over time", ["Part", "Requests", "Failed", "Median", "95% within"], rows, true)}
<h2>Command</h2>
<pre>${escaped(launch.command)}</pre>`;
  return reportPage({
    kind: "Load report",
    name: `${label(settings.site, SITES)} on ${settings.environment}`,
    verdict: loadVerdict(launch),
    style: CHART_STYLE,
    body,
  });
}
