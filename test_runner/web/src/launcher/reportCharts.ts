import { ENGLISH } from "../language/languages";
import { escaped } from "./download";
import type { LoadLaunch } from "./loadRun";
import { linePath, timeTop, windows, type Window } from "./responseTimes";

/** Reports are always in English. */
const { format } = ENGLISH;

/** One bar of a chart. */
export interface Column {
  label: string;
  value: number;
  /** Written above the bar. */
  text?: string;
  /** Shown when the pointer rests on it. */
  title: string;
  color: string;
}

export const MEDIAN = "#2f6f9f";
export const PERCENTILE = "#b8430f";

/** The labels are text of the page and not of the drawing, so they stay readable on a phone. */
export const CHART_STYLE = `
.chart { break-inside: avoid; margin: 1rem 0 0; }
.chart figcaption { font-weight: 600; margin-bottom: .75rem; }
.key { display: flex; flex-wrap: wrap; font-size: .875rem; gap: .25rem 1.25rem; margin-bottom: .75rem; }
.key span::before { background: var(--color); content: ""; display: inline-block; height: 3px; margin-right: .4rem; vertical-align: middle; width: 1rem; }
.plot { display: grid; font-size: .8125rem; grid-template-columns: auto minmax(0, 1fr); font-variant-numeric: tabular-nums; }
.scale { color: #5f5952; display: flex; flex-direction: column; justify-content: space-between; margin: -.6rem .5rem -.6rem 0; text-align: right; }
.area { background: linear-gradient(#e7e1d5, #e7e1d5) 0 50% / 100% 1px no-repeat; border-bottom: 1px solid #1d1a17; border-top: 1px solid #e7e1d5; height: 13rem; }
.area svg { display: block; height: 100%; overflow: visible; width: 100%; }
.area path { fill: none; stroke-linecap: round; stroke-linejoin: round; stroke-width: 2; vector-effect: non-scaling-stroke; }
.area rect { fill: transparent; } .area rect:hover { fill: #1d1a1714; }
.ends { color: #5f5952; display: flex; grid-column: 2; justify-content: space-between; padding-top: .35rem; }
.columns { display: flex; } .columns > div { flex: 1 1 0; min-width: 0; text-align: center; }
.columns .slot { align-items: center; border-bottom: 1px solid #1d1a17; display: flex; flex-direction: column; height: 11rem; justify-content: flex-end; }
.columns .slot i { border-radius: 4px 4px 0 0; display: block; flex: none; max-width: 24px; width: calc(100% - 2px); }
.columns .name { color: #5f5952; font-size: .8125rem; padding-top: .35rem; }
.columns b { font-size: .8125rem; font-variant-numeric: tabular-nums; font-weight: 600; }
`;

function hover(part: Window, length: number): string {
  const x = (100 * part.start) / length;
  const width = (100 * (part.end - part.start)) / length;
  const text = `${part.start / 1000} to ${part.end / 1000} s: median ${format.milliseconds(part.median)}, 95% within ${format.milliseconds(part.percentile95)}`;
  return `<rect x="${x.toFixed(2)}" y="0" width="${width.toFixed(2)}" height="100"><title>${escaped(text)}</title></rect>`;
}

/** How the response times went over the launch. */
export function timeline(launch: LoadLaunch): string {
  const parts = windows(launch);
  const top = timeTop(parts);
  const { length } = launch;
  const line = (value: (part: Window) => number, color: string) =>
    `<path d="${linePath(parts, value, top, length)}" stroke="${color}"/>`;
  return `<figure class="chart"><figcaption>Response time over time</figcaption>
<div class="key"><span style="--color:${PERCENTILE}">95% of requests were faster</span><span style="--color:${MEDIAN}">Half were faster (median)</span></div>
<div class="plot"><div class="scale"><span>${format.milliseconds(top)}</span><span>${format.milliseconds(top / 2)}</span><span>0</span></div>
<div class="area"><svg viewBox="0 0 100 100" preserveAspectRatio="none" role="img" aria-label="Median and 95% response time during the launch. The table below has the figures.">
${line(({ percentile95 }) => percentile95, PERCENTILE)}${line(({ median }) => median, MEDIAN)}${parts.map((part) => hover(part, length)).join("")}</svg></div>
<div class="ends"><span>0 s</span><span>${escaped(format.duration(length))}</span></div></div></figure>`;
}

/** Bars beside each other, all from the same baseline. */
export function columns(caption: string, bars: Column[]): string {
  const top = Math.max(1e-9, ...bars.map(({ value }) => value));
  // The highest bar leaves room for the text above it.
  const height = (value: number) => (value > 0 ? Math.max(1, (85 * value) / top) : 0);
  return `<figure class="chart"><figcaption>${escaped(caption)}</figcaption><div class="columns">${bars
    .map(
      ({ label, value, text, title, color }) =>
        `<div title="${escaped(title)}"><div class="slot">${text ? `<b>${escaped(text)}</b>` : ""}<i style="background:${color};height:${height(value).toFixed(1)}%"></i></div><div class="name">${escaped(label)}</div></div>`,
    )
    .join("")}</div></figure>`;
}
