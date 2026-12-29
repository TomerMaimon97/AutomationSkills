import { measure, within, type LoadLaunch, type Measure } from "./loadRun";

const MOST_WINDOWS = 40;

/** What was measured in one short part of a launch. */
export interface Window extends Measure {
  start: number;
  end: number;
}

/** The launch in at most 40 equal parts of whole seconds. */
export function windows({ requests, length, planned }: LoadLaunch): Window[] {
  const width = Math.max(1, Math.ceil(planned / 1000 / MOST_WINDOWS)) * 1000;
  // A last part of a moment holds too few requests to say anything.
  return Array.from({ length: Math.floor(length / width) }, (_, index) => {
    const start = index * width;
    const end = start + width;
    return { start, end, ...measure(within(requests, start, end), width) };
  });
}

/** A round number that is at least as large, for the top of a scale. */
export function roundTop(value: number): number {
  if (value <= 0) return 1;
  const size = 10 ** Math.floor(Math.log10(value));
  return ([1, 2, 4, 5, 6, 8, 10].find((step) => step * size >= value) ?? 10) * size;
}

/** The scale of response times on the charts of one launch. */
export function timeTop(parts: Window[]): number {
  return roundTop(Math.max(0, ...parts.map(({ percentile95 }) => percentile95)));
}

/** The path of a line in a drawing of 100 by 100, which is stretched to its place. */
export function linePath(
  parts: Window[],
  value: (part: Window) => number,
  top: number,
  length: number,
): string {
  return parts
    .filter(({ requests }) => requests > 0)
    .map((part, index) => {
      const x = (100 * (part.start + part.end)) / 2 / length;
      const y = 100 - (100 * value(part)) / top;
      return `${index ? "L" : "M"}${x.toFixed(2)},${y.toFixed(2)}`;
    })
    .join("");
}

export function milliseconds(value: number): string {
  return `${Math.round(value).toLocaleString("en-GB")} ms`;
}

export function share(measured: Measure): string {
  return `${((100 * measured.failures) / Math.max(1, measured.requests)).toFixed(1)}%`;
}
