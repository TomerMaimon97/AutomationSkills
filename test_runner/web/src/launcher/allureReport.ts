import type { ResultStatus } from "../api/client";
import { nameOf } from "../kinds/kind";
import { ENGLISH } from "../language/languages";
import { escaped } from "./download";
import type { FinishedLaunch } from "./finished";
import type { Slot } from "./schedule";

/** Reports are always in English. */
const { texts } = ENGLISH;

/** Allure's own report without results, made by `npm run report`. */
const EMPTY_REPORT = "/allure-report.txt";
const PLACES = ["%NAME%", "%OPTIONS%", "%DATA%"];
const ORDER = ["failed", "broken", "passed", "skipped", "unknown"] as const;
const SEVERITIES = ["blocker", "critical", "normal", "minor", "trivial", "unset"];
const BY_PRIORITY: Record<string, string> = { high: "critical", medium: "normal", low: "minor" };
const BINS = 10;

type AllureStatus = (typeof ORDER)[number];
type Statistic = { total: number } & Partial<Record<AllureStatus, number>>;

/** pytest reports a known defect as an expected failure, which Allure shows as skipped. */
function allureStatus(status: ResultStatus): AllureStatus {
  return status === "known_defect" ? "skipped" : status;
}

function identifier(): string {
  return crypto.randomUUID().replaceAll("-", "");
}

function base64(value: unknown): string {
  const bytes = new TextEncoder().encode(JSON.stringify(value));
  let binary = "";
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return btoa(binary);
}

/** Text in a script. The browser would end the script at a closing tag inside it. */
function inScript(value: unknown): string {
  return JSON.stringify(value).replaceAll("<", "\\u003c");
}

function statistic(statuses: AllureStatus[]): Statistic {
  const counts: Statistic = { total: statuses.length };
  for (const status of statuses) counts[status] = (counts[status] ?? 0) + 1;
  return counts;
}

/** One test in the forms that Allure's lists and pages need. */
function describe({ result, worker, start }: Slot, runStart: number) {
  const [file = "", test = ""] = result.test.split("::");
  const parts = file.replace(/\.py$/, "").split("/");
  const suite = parts.pop() ?? "";
  const parentSuite = parts.join(".");
  const fullName = `${parentSuite}.${suite}#${test}`;
  const browser = /browser_name='(\w+)'/.exec(result.parameters ?? "")?.[1];
  const name = browser ? `${test}[${browser}]` : test;
  const id = identifier();
  const testCase = identifier();
  const parameters = browser
    ? [{ name: "browser_name", value: `'${browser}'`, hidden: false, excluded: false, masked: false }]
    : [];
  const begin = Math.round(runStart + start);
  const status = allureStatus(result.status);
  const tags = result.record.content.tags ?? [];
  const labels = [
    ...tags.map((value) => ({ name: "tag", value })),
    { name: "parentSuite", value: parentSuite },
    { name: "suite", value: suite },
    { name: "host", value: "launcher" },
    { name: "thread", value: `gw${worker}` },
    { name: "framework", value: "pytest" },
    { name: "severity", value: BY_PRIORITY[result.record.content.priority ?? ""] ?? "normal" },
  ];
  const groupedLabels: Record<string, string[]> = {};
  for (const { name: key, value } of labels) (groupedLabels[key] ??= []).push(value);
  const steps = result.steps ?? [];
  const part = result.duration_ms / Math.max(1, steps.length);
  const message = result.bug_id
    ? `Known defect ${result.bug_id}: ${result.message ?? ""}`
    : (result.message ?? "");
  const error = message ? { message } : {};
  const links = [result.case_id, result.bug_id].flatMap((record, index) =>
    record
      ? [
          {
            name: record,
            url: `${window.location.origin}/${index ? "bugs" : "cases"}/${record}`,
            type: index ? "issue" : "tms",
          },
        ]
      : [],
  );
  const common = { id, name, status, start: begin, duration: result.duration_ms };
  const retryHash = `${testCase}.${id}`;
  return {
    ...common,
    parentSuite,
    suite,
    fullName,
    retryHash,
    tags,
    labels,
    severity: groupedLabels["severity"]?.[0] ?? "unset",
    parameters,
    thread: `gw${worker}`,
    details: {
      ...common,
      stop: begin + result.duration_ms,
      fullName,
      retryHash,
      testCaseHash: testCase,
      parametersHash: id,
      environmentHash: null,
      flaky: false,
      muted: false,
      known: result.status === "known_defect",
      isRetry: false,
      labels,
      groupedLabels,
      parameters,
      links,
      steps: steps.map((step, index) => ({
        stepId: identifier(),
        name: step.name,
        status: allureStatus(step.status),
        steps: [],
        parameters: [],
        start: Math.round(begin + index * part),
        stop: Math.round(begin + (index + 1) * part),
        duration: Math.round(part),
        type: "step",
        hasSimilarErrorInSubSteps: false,
      })),
      error,
      testCase: { id: testCase, externalId: testCase, name: test, fullName },
      environment: "default",
      setup: [],
      teardown: [],
      description: result.title,
      history: [],
      retries: [],
      attachments: [],
      breadcrumbs: [[parentSuite, suite]],
      categories: [],
      titlePath: [...parts, `${suite}.py`],
      order: 0,
      groupOrder: 1,
      retry: false,
      retriesCount: 0,
    },
  };
}

type Test = ReturnType<typeof describe>;

/** The tests in two levels: the folder, and in it the file. */
function tree(tests: Test[]) {
  const groupsById: Record<string, object> = {};
  const roots: string[] = [];
  for (const [folder, inFolder] of Map.groupBy(tests, ({ parentSuite }) => parentSuite)) {
    const nodeId = identifier();
    roots.push(nodeId);
    const groups = [...Map.groupBy(inFolder, ({ suite }) => suite)].map(([file, inFile]) => {
      const id = identifier();
      groupsById[id] = {
        nodeId: id,
        name: file,
        statistic: statistic(inFile.map(({ status }) => status)),
        leaves: inFile.map((test) => test.id),
      };
      return id;
    });
    groupsById[nodeId] = {
      nodeId,
      name: folder,
      statistic: statistic(inFolder.map(({ status }) => status)),
      groups,
    };
  }
  const leaves = tests.map(({ id, retryHash, name, status, duration, start, parameters, tags }, index) => [
    id,
    {
      nodeId: id,
      id: retryHash,
      name,
      status,
      duration,
      flaky: false,
      start,
      retry: false,
      retriesCount: 0,
      retriesStatusChange: false,
      parameters: parameters.map(({ value }) => value),
      tags,
      groupOrder: index + 1,
    },
  ]);
  return { root: { groups: roots, leaves: [] }, groupsById, leavesById: Object.fromEntries(leaves) };
}

function charts(tests: Test[]) {
  const longest = Math.max(1, ...tests.map(({ duration }) => duration));
  const width = longest / BINS;
  const durations = Array.from({ length: BINS }, (_, bin) => ({
    from: Math.round(bin * width),
    to: Math.round((bin + 1) * width),
    tests: tests.filter(({ duration }) => Math.min(BINS - 1, Math.floor(duration / width)) === bin)
      .length,
  }));
  const none = Object.fromEntries(ORDER.map((status) => [status, 0]));
  const general = [
    { type: "currentStatus", title: "Current status", data: statistic(tests.map((t) => t.status)) },
    {
      type: "testResultSeverities",
      title: "Test results by severities",
      levels: SEVERITIES,
      statuses: ["passed", "failed", "broken", "skipped", "unknown"],
      data: SEVERITIES.map((id) => {
        const own = tests.filter(({ severity }) => severity === id);
        return { id, ...none, ...statistic(own.map(({ status }) => status)) };
      }),
    },
    {
      type: "durations",
      title: "Durations histogram",
      groupBy: "none",
      keys: { tests: "none" },
      data: durations,
    },
  ];
  return {
    general: Object.fromEntries(general.map((chart) => [crypto.randomUUID(), chart])),
    byEnv: {},
  };
}

/** The ring of results, whose shapes Allure expects ready to draw. */
function pie(counts: Statistic) {
  const point = (radius: number, share: number) => {
    const angle = 2 * Math.PI * share;
    return `${(radius * Math.sin(angle)).toFixed(3)},${(-radius * Math.cos(angle)).toFixed(3)}`;
  };
  let from = 0;
  const slices = ORDER.flatMap((status) => {
    const count = counts[status];
    if (!count) return [];
    // A full circle would begin and end at one point, and then nothing is drawn.
    const to = from + Math.min(count / counts.total, 0.9999);
    const isLarge = to - from > 0.5 ? 1 : 0;
    const d =
      `M${point(50, from)}A50,50,0,${isLarge},1,${point(50, to)}` +
      `L${point(40, to)}A40,40,0,${isLarge},0,${point(40, from)}Z`;
    from = to;
    return [{ d, status, count }];
  });
  return { slices, percentage: Math.floor((100 * (counts.passed ?? 0)) / counts.total) };
}

/** Everything that the report reads, under the names that Allure gives it. */
function files(tests: Test[], environment: [string, string][]): Record<string, unknown> {
  const counts = statistic(tests.map(({ status }) => status));
  const listed = {
    "statistic.json": counts,
    "pie_chart.json": pie(counts),
    "tree.json": tree(tests),
    "nav.json": tests.map(({ id }) => id),
    "categories.json": { roots: [], nodes: {} },
    "resolution-categories.json": { groups: [] },
    "variables.json": {},
    "search-index.json": tests.map((test) => ({
      id: test.id,
      nodeId: test.id,
      name: test.name,
      titlePath: test.details.titlePath.join(" "),
      fullName: test.fullName,
      retryHash: test.retryHash,
      labels: test.labels.map(({ name, value }) => `${name}:${value} ${value}`).join(" "),
      tags: test.tags.join(" "),
    })),
  };
  const named = Object.entries(listed).flatMap(([name, value]) => [
    [`widgets/${name}`, value],
    [`widgets/default/${name}`, value],
  ]);
  return {
    ...Object.fromEntries(named),
    "widgets/charts.json": charts(tests),
    "widgets/timeline.json": tests.map((test) => ({
      id: test.id,
      retryHash: test.retryHash,
      name: test.name,
      status: test.status,
      flaky: false,
      isRetry: false,
      environment: "default",
      environmentName: "default",
      host: "launcher",
      thread: test.thread,
      start: test.start,
      duration: test.duration,
    })),
    "widgets/tree-filters.json": {
      tags: [...new Set(tests.flatMap(({ tags }) => tags))].sort(),
      categories: [],
    },
    "widgets/environments.json": [{ id: "default", name: "default" }],
    "widgets/allure_environment.json": environment.map(([name, value]) => ({
      name,
      values: [value],
    })),
    "widgets/quality-gate.json": {},
    "widgets/globals.json": { errors: [], attachments: [] },
    ...Object.fromEntries(
      tests.flatMap((test) => [
        [`data/test-results/${test.id}.json`, test.details],
        [
          `data/test-env-groups/${test.retryHash}.json`,
          {
            id: test.retryHash,
            fullName: test.fullName,
            name: test.name,
            status: test.status,
            testResultsByEnv: { default: test.id },
          },
        ],
      ]),
    ),
  };
}

/** The launch as a real Allure report in one file. */
export async function allureReport(launch: FinishedLaunch): Promise<string> {
  const answer = await fetch(EMPTY_REPORT).catch(() => undefined);
  const page = answer?.ok ? await answer.text() : "";
  if (!PLACES.every((place) => page.includes(place))) {
    throw new Error("report");
  }
  const { settings, slots, startedAt, length } = launch;
  const name = `${nameOf(settings.site)} on ${settings.environment} (simulated)`;
  const start = startedAt.getTime();
  const summary = { start, stop: Math.round(start + length), duration: Math.round(length) };
  const tests = slots
    .toSorted((one, other) => one.start - other.start)
    .map((slot) => describe(slot, start));
  const options = {
    id: "awesome",
    reportName: name,
    logo: "",
    theme: "auto",
    reportLanguage: "en",
    createdAt: summary.stop,
    reportUuid: crypto.randomUUID(),
    groupBy: ["parentSuite", "suite"],
    cacheKey: String(summary.stop),
    runSummary: summary,
    runSummaryByEnv: { default: summary },
    layout: "base",
    allureVersion: "3.34.1",
    sections: ["charts", "timeline"],
    defaultSection: "",
  };
  const environment: [string, string][] = [
    ["Run", texts.launcher.demo],
    ["Site", settings.site],
    ["Environment", settings.environment],
    ["Browser", settings.browser],
    ["Nodes", String(launch.schedule.workers)],
  ];
  const data = Object.fromEntries(
    Object.entries(files(tests, environment)).map(([path, value]) => [path, base64(value)]),
  );
  // Functions, because "$" has a meaning in a replacement text.
  return page
    .replace("%NAME%", () => escaped(name))
    .replace("%OPTIONS%", () => inScript(options))
    .replace("%DATA%", () => inScript(data));
}
