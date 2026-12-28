import type { ResultStatus, RunSummary } from "../api/client";
import { label } from "../components/Value";
import { options, SITES, words } from "./kind";

/** In the order of the server: what needs attention comes first. */
export const STATUSES: ResultStatus[] = ["failed", "broken", "known_defect", "skipped", "passed"];

export const RUN_FILTERS = [
  { name: "environment", label: "Environment", options: options("staging", "preprod", "prod") },
];

/** Red never touches green, which some people cannot tell apart. The words say it as well. */
export const BAR_ORDER: ResultStatus[] = ["passed", "known_defect", "skipped", "broken", "failed"];

const DATE = new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "short" });

export function moment(time: string): string {
  return DATE.format(new Date(time));
}

export function target(run: RunSummary): string {
  return `${label(run.site, SITES)} on ${run.environment}`;
}

/** How many tests ended in this run. */
export function resultCount(run: RunSummary): number {
  return Object.values(run.counts).reduce((sum, count) => sum + count, 0);
}

function passRate(run: RunSummary): number {
  return Math.round((100 * (run.counts.passed ?? 0)) / Math.max(1, resultCount(run)));
}

/** The share that passed, and the change since the run before it on the same site and environment. */
export function passTrend(run: RunSummary, runs: RunSummary[]): string {
  const rate = passRate(run);
  const before = runs
    .slice(runs.indexOf(run) + 1)
    .find((other) => other.site === run.site && other.environment === run.environment);
  if (!before) return `${rate}% passed`;
  const change = rate - passRate(before);
  if (change === 0) return `${rate}% passed, the same as the run before`;
  const points = Math.abs(change) === 1 ? "point" : "points";
  return `${rate}% passed, ${change > 0 ? "up" : "down"} ${Math.abs(change)} ${points} since the run before`;
}

export function duration(milliseconds: number): string {
  const seconds = milliseconds / 1000;
  if (seconds < 60) return `${seconds.toFixed(1)} s`;
  return `${Math.floor(seconds / 60)} min ${Math.round(seconds % 60)} s`;
}

export function runTime(run: RunSummary): string {
  return duration(Date.parse(run.finished_at) - Date.parse(run.started_at));
}

/** The commit as people know it, and whether the code differed from it. */
export function version(commit: string): string {
  if (!commit) return "Not recorded";
  return commit.slice(0, 7) + (commit.endsWith("-dirty") ? " with changes" : "");
}

/** Turn `tests/ui/test_home_page.py::test_shop_opens` into "Shop opens". */
export function testTitle(test: string): string {
  return words((test.split("::").pop() ?? test).replace(/^test_/, ""));
}
