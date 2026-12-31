import { nameOf } from "../kinds/kind";
import { counted } from "../language/en/common";
import { ENGLISH } from "../language/languages";
import { escaped } from "./download";
import { loadVerdict, measure, type LoadLaunch, type LoadRequest } from "./loadRun";
import { CHART_STYLE, columns, MEDIAN, timeline, type Column } from "./reportCharts";
import { fact, reportPage, table } from "./reportPage";
import { roundTop, share, windows } from "./responseTimes";

/** Reports are always in English. */
const { format } = ENGLISH;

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
      text: count ? format.number(count) : "",
      title: `${counted(count, "request")} from ${Math.round(from)} to ${format.milliseconds(to)}`,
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
    format.milliseconds(part.median),
    format.milliseconds(part.percentile95),
  ]);
  const body = `<dl class="facts counts">${[
    fact("Requests", format.number(total.requests)),
    fact("Failed", format.number(total.failures)),
    fact("Per second", total.perSecond.toFixed(1)),
    fact("Median", format.milliseconds(total.median)),
    fact("95% within", format.milliseconds(total.percentile95)),
  ].join("")}</dl>
<dl class="facts">${[
    fact("Started", format.moment(startedAt.toISOString())),
    fact("Visitors", String(settings.load.visitors)),
    fact("Time", format.duration(length)),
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
    name: `${nameOf(settings.site)} on ${settings.environment}`,
    verdict: loadVerdict(launch, ENGLISH),
    style: CHART_STYLE,
    body,
  });
}
