import type { ResultStatus, RunSummary } from "../api/client";
import type { Language } from "../language/languages";
import { ENVIRONMENTS, nameOf, words } from "./kind";

/** In the order of the server: what needs attention comes first. */
export const STATUSES: ResultStatus[] = ["failed", "broken", "known_defect", "skipped", "passed"];

export const RUN_FILTERS = [{ name: "environment", options: ENVIRONMENTS }] as const;

/** Red never touches green, which some people cannot tell apart. The words say it as well. */
export const BAR_ORDER: ResultStatus[] = ["passed", "known_defect", "skipped", "broken", "failed"];

/** What was tested, such as "Toolshop on preprod". */
export function target(
  { site, environment }: Pick<RunSummary, "site" | "environment">,
  { texts }: Pick<Language, "texts">,
): string {
  return texts.runs.target(nameOf(site), environment);
}

/** How many tests ended in this run. */
export function resultCount(run: RunSummary): number {
  return Object.values(run.counts).reduce((sum, count) => sum + count, 0);
}

function passRate(run: RunSummary): number {
  return Math.round((100 * (run.counts.passed ?? 0)) / Math.max(1, resultCount(run)));
}

/** The share that passed, and the change since the run before it on the same site and environment. */
export function passTrend(run: RunSummary, runs: RunSummary[], { texts }: Language): string {
  const rate = passRate(run);
  const before = runs
    .slice(runs.indexOf(run) + 1)
    .find((other) => other.site === run.site && other.environment === run.environment);
  if (!before) return texts.runs.passed(rate);
  const change = rate - passRate(before);
  return change === 0 ? texts.runs.passedSame(rate) : texts.runs.passedChanged(rate, change);
}

export function runTime(run: RunSummary, { format }: Language): string {
  return format.duration(Date.parse(run.finished_at) - Date.parse(run.started_at));
}

/** The commit as people know it, and whether the code differed from it. */
export function version(commit: string, { texts }: Language): string {
  if (!commit) return texts.runs.notRecorded;
  const short = commit.slice(0, 7);
  return commit.endsWith("-dirty") ? texts.runs.withChanges(short) : short;
}

/** Turn `tests/ui/test_home_page.py::test_shop_opens` into "Shop opens". */
export function testTitle(test: string): string {
  return words((test.split("::").pop() ?? test).replace(/^test_/, ""));
}
