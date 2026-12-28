import type { ResultStatus, RunSummary } from "../api/client";
import { label } from "../components/Value";
import { options, SITES, words } from "./kind";

/** In the order of the server: what needs attention comes first. */
export const STATUSES: ResultStatus[] = ["failed", "broken", "known_defect", "skipped", "passed"];

export const RUN_FILTERS = [
  { name: "site", label: "Site", options: SITES },
  { name: "environment", label: "Environment", options: options("staging", "preprod", "prod") },
];

const DATE = new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "short" });

export function moment(time: string): string {
  return DATE.format(new Date(time));
}

export function target(run: RunSummary): string {
  return `${label(run.site, SITES)} on ${run.environment}`;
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
