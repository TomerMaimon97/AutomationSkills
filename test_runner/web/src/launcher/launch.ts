import type {
  ApiClient,
  BugContent,
  CaseContent,
  ResultStatus,
  Run,
  RunList,
  RunResult,
  SiteName,
  StoredRecord,
} from "../api/client";
import { testTitle } from "../kinds/runs";
import type { LoadKind, LoadPlan } from "./loadRun";
import { schedule, type Schedule } from "./schedule";

export type Case = StoredRecord<CaseContent>;
export type Bug = StoredRecord<BugContent>;
export type Environment = Run["environment"];
export type Suite = "all" | "smoke" | "api" | "ui" | "accessibility" | LoadKind;
export type Browser = "chromium" | "firefox" | "webkit";

export interface Settings {
  site: SiteName;
  environment: Environment;
  suite: Suite;
  /** Empty for all pages. */
  pages: string[];
  browser: Browser;
  workers: number;
  hasRetries: boolean;
  /** Only a load or stress launch uses it. */
  load: LoadPlan;
}

/** How one test of a launch ends. */
export interface LaunchResult extends RunResult {
  title: string;
  record: Case;
  tries: number;
}

export interface Launch {
  settings: Settings;
  /** The open bugs of the site, which explain what its accessibility scans find. */
  bugs: Bug[];
  command: string;
  startedAt: Date;
  schedule: Schedule;
}

const BROWSER = /browser_name='(\w+)'/;
const LEVEL_TIMES: Record<string, [number, number]> = {
  api: [90, 900],
  contract: [200, 1500],
  ui: [1200, 6500],
  accessibility: [2500, 7000],
  e2e: [9000, 18000],
  load: [15000, 20000],
};
const DEFECT_SHARE = 0.6;
const FAILURE_SHARE = 0.03;
const SECOND_TRY_SHARE = 0.5;
/** Written as a real scan writes it, because the accessibility report reads it. */
const NEW_PROBLEM =
  "AssertionError: new severe accessibility problems: expected [], got [Violation(rule='color-contrast', element='.text-muted')]";

export function isLoad(suite: Suite): suite is LoadKind {
  return suite === "load" || suite === "stress";
}

/** Whether a bug is known to affect a test there. A bug without environments affects all. */
export function affects(bug: Bug, record: Case, environment: Environment): boolean {
  const { test_cases, environments } = bug.content;
  return (
    (test_cases ?? []).includes(record.id) &&
    (!environments?.length || environments.includes(environment))
  );
}

/** The folder of a test, such as "ui" for `tests/ui/toolshop/test_home_page.py::test_shop_opens`. */
export function folder(record: Case): string {
  return record.linked_test?.split("/")[1] ?? "";
}

/** The automated cases that the settings choose. */
export function chosenCases(cases: Case[], settings: Settings): Case[] {
  const { environment, suite, pages } = settings;
  return cases.filter((record) => {
    const { content } = record;
    return (
      record.linked_test !== null &&
      (content.environments ?? []).includes(environment) &&
      (pages.length === 0 || pages.includes(content.page)) &&
      (suite === "all" ||
        (suite === "smoke"
          ? (content.tags ?? []).includes("smoke")
          : folder(record) === (isLoad(suite) ? "stress" : suite)))
    );
  });
}

/** The command that would start the same tests. */
export function command(cases: Case[], settings: Settings): string {
  const { site, environment, suite, pages, browser, workers, hasRetries } = settings;
  const files = new Set(cases.map((record) => record.linked_test?.split("::")[0] ?? ""));
  return [
    "uv run pytest",
    ...(pages.length > 0 ? files : []),
    `--site ${site} --env ${environment}`,
    // pytest takes files or a suite, never both.
    ...(suite === "all" ? [] : pages.length === 0 ? [`--suite ${suite}`] : []),
    ...(suite === "smoke" && pages.length > 0 ? ["-m smoke"] : []),
    ...(browser === "chromium" ? [] : [`--browser ${browser}`]),
    ...(workers > 1 ? [`-n ${workers}`] : []),
    ...(hasRetries ? ["--retries 1"] : []),
  ].join(" ");
}

/** The results of the latest uploaded run, for the site and environment. */
async function latestResults(api: ApiClient, { site, environment }: Settings) {
  const query = new URLSearchParams({ site, environment });
  const { items } = await api.get<RunList>(`/api/runs?${query}`);
  return items[0] ? (await api.get<Run>(`/api/runs/${items[0].id}`)).results : [];
}

function between([least, most]: [number, number]): number {
  return Math.round(least + Math.random() * (most - least));
}

/** Makes up how a test ends that the latest run did not include. Most of them pass. */
function madeUp(record: Case, bugs: Bug[], { environment, browser }: Settings): RunResult {
  const { content, linked_test } = record;
  const kind = folder(record);
  const isInBrowser = kind !== "api" && kind !== "stress";
  const bug = bugs.find((known) => affects(known, record, environment));
  let status: ResultStatus = "passed";
  if (bug && Math.random() < DEFECT_SHARE) status = "known_defect";
  else if (Math.random() < FAILURE_SHARE) status = "failed";
  const messages: Partial<Record<ResultStatus, string>> = {
    known_defect: bug?.content.title ?? "",
    failed:
      kind === "accessibility"
        ? NEW_PROBLEM
        : isInBrowser
          ? "AssertionError: the page did not show the expected result\nError: element(s) not found\nCall log:\n  - Expect \"to_be_visible\" with timeout 5000ms"
          : "AssertionError: expected 200, got 503: the server is busy",
  };
  const steps = (content.steps ?? []).map(({ action }) => ({
    name: action.slice(0, 500),
    status: "passed" as ResultStatus,
  }));
  const last = steps.at(-1);
  if (last && status !== "passed") last.status = "failed";
  return {
    test: linked_test ?? "",
    status,
    duration_ms: between(LEVEL_TIMES[content.level] ?? [1000, 5000]),
    parameters: isInBrowser ? `browser_name='${browser}'` : "",
    case_id: record.id,
    bug_id: status === "known_defect" && bug ? bug.id : null,
    message: messages[status] ?? "",
    steps,
  };
}

/** Failed tests run once more. A made-up failure may then pass; a real one stays. */
function tryAgain(result: RunResult, isReal: boolean): { result: RunResult; tries: number } {
  if (result.status !== "failed" && result.status !== "broken") return { result, tries: 1 };
  const again = { ...result, duration_ms: result.duration_ms * 2 };
  if (isReal || Math.random() > SECOND_TRY_SHARE) return { result: again, tries: 2 };
  const steps = (result.steps ?? []).map((step) => ({
    ...step,
    status: "passed" as ResultStatus,
  }));
  return { result: { ...again, status: "passed", message: "", steps }, tries: 2 };
}

/**
 * Decides beforehand how every test ends and when. Nothing is started anywhere: the page
 * then only plays this. Tests of the latest uploaded run end as they did there.
 */
export async function prepare(
  api: ApiClient,
  cases: Case[],
  bugs: Bug[],
  settings: Settings,
): Promise<Launch> {
  const real = await latestResults(api, settings);
  const results = cases.flatMap((record): LaunchResult[] => {
    const known = real.filter(({ case_id, parameters }) => {
      const browser = BROWSER.exec(parameters ?? "")?.[1];
      return case_id === record.id && (!browser || browser === settings.browser);
    });
    const own = known.length > 0 ? known : [madeUp(record, bugs, settings)];
    return own.map((first) => {
      const { result, tries } = settings.hasRetries
        ? tryAgain(first, known.length > 0)
        : { result: first, tries: 1 };
      return { ...result, title: testTitle(result.test), record, tries };
    });
  });
  return {
    settings,
    bugs,
    command: command(cases, settings),
    startedAt: new Date(),
    schedule: schedule(results, settings.workers),
  };
}
