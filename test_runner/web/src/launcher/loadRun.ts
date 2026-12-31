import type { Language } from "../language/languages";
import type { Settings } from "./launch";

/** Load keeps the same number of visitors. Stress adds visitors in steps. */
export type LoadKind = "load" | "stress";

export interface LoadPlan {
  /** For stress, those of the last step. */
  visitors: number;
  /** For stress, the length of each step. */
  seconds: number;
}

interface Range {
  min: number;
  max: number;
}

/** Load tests may run only here, as in `config/sites`. */
export const LOAD_HOME = { site: "toolshop", environment: "preprod" } as const;
/** The first values and the limits are those of `config/sites/toolshop/preprod.yaml`. */
export const LOAD_START: Record<LoadKind, LoadPlan> = {
  load: { visitors: 5, seconds: 20 },
  stress: { visitors: 50, seconds: 20 },
};
export const LOAD_LIMITS: Record<LoadKind, { visitors: Range; seconds: Range }> = {
  load: { visitors: { min: 1, max: 50 }, seconds: { min: 5, max: 300 } },
  stress: { visitors: { min: 10, max: 50 }, seconds: { min: 5, max: 60 } },
};
export const STEPS = 5;

/** One answered request. Times are in milliseconds. */
export interface LoadRequest {
  /** When its answer came, since the first visitor arrived. */
  end: number;
  time: number;
  hasFailed: boolean;
}

export interface LoadStep {
  visitors: number;
  start: number;
  end: number;
}

export interface LoadLaunch {
  kind: LoadKind;
  settings: Settings;
  command: string;
  startedAt: Date;
  steps: LoadStep[];
  /** In the order of their answers. */
  requests: LoadRequest[];
  length: number;
  /** The length that was planned, which is longer when the launch was stopped. */
  planned: number;
}

export interface Measure {
  requests: number;
  failures: number;
  perSecond: number;
  median: number;
  percentile95: number;
}

export type StepState = "held" | "slow" | "failing" | "stopped";

export interface MeasuredStep extends LoadStep, Measure {
  state: StepState;
}

/** When a step no longer holds. Both are choices of the report: nobody has agreed on limits. */
export const MOST_FAILED = 0.01;
export const MOST_SLOWER = 3;

const USUAL_TIME = 120;
const SPREAD = 0.35;
/** Visitors that the made-up shop can serve before it slows down. */
const CAPACITY: [number, number] = [30, 45];
/** The pause of `LoadUser` between two requests. */
const PAUSE: [number, number] = [500, 1500];

function visitorsPerStep({ visitors }: LoadPlan): number[] {
  return Array.from({ length: STEPS }, (_, step) => Math.round((visitors * (step + 1)) / STEPS));
}

/** The command that would start the same load. Stress is one load test after another. */
export function loadCommand(kind: LoadKind, plan: LoadPlan): string {
  const test = (visitors: string) =>
    `uv run pytest --site ${LOAD_HOME.site} --env ${LOAD_HOME.environment} --suite load ` +
    `--users ${visitors} --run-time ${plan.seconds}`;
  if (kind === "load") return test(String(plan.visitors));
  return `for users in ${visitorsPerStep(plan).join(" ")}; do ${test("$users")}; done`;
}

export function describePlan(kind: LoadKind, plan: LoadPlan, { texts }: Language): string {
  const { load } = texts.launcher;
  const time = texts.units.seconds(String(plan.seconds));
  if (kind === "load") return load.plan(plan.visitors, time);
  return load.stressPlan(visitorsPerStep(plan).join(", "), time);
}

function between([least, most]: [number, number]): number {
  return least + Math.random() * (most - least);
}

/** A number around 0, as the times of a real server spread around their usual value. */
function spread(): number {
  return Math.sqrt(-2 * Math.log(1 - Math.random())) * Math.cos(2 * Math.PI * Math.random());
}

/** Everything that the visitors of one step ask for. */
function visit({ visitors, start, end }: LoadStep, capacity: number): LoadRequest[] {
  const use = visitors / capacity;
  const slower = 1 + 0.3 * use + 18 * Math.max(0, use - 0.7) ** 2;
  const failing = Math.min(0.4, 0.6 * Math.max(0, use - 0.95));
  return Array.from({ length: visitors }, () => {
    const own: LoadRequest[] = [];
    let now = start;
    for (;;) {
      const time = Math.round(USUAL_TIME * slower * Math.exp(SPREAD * spread()));
      now += time;
      if (now > end) return own;
      own.push({ end: now, time, hasFailed: Math.random() < failing });
      now += between(PAUSE);
    }
  }).flat();
}

/** Makes up every request beforehand. Nothing is sent: the page then only plays this. */
export function prepareLoad(kind: LoadKind, settings: Settings): LoadLaunch {
  const plan = settings.load;
  const length = plan.seconds * 1000;
  const visitors = kind === "load" ? [plan.visitors] : visitorsPerStep(plan);
  const steps = visitors.map((count, index) => ({
    visitors: count,
    start: index * length,
    end: (index + 1) * length,
  }));
  const capacity = between(CAPACITY);
  return {
    kind,
    settings,
    command: loadCommand(kind, plan),
    startedAt: new Date(),
    steps,
    requests: steps
      .flatMap((step) => visit(step, capacity))
      .sort((one, other) => one.end - other.end),
    length: steps.length * length,
    planned: steps.length * length,
  };
}

/** The part of a launch until a moment, for the page while it plays and when it is stopped. */
export function until(launch: LoadLaunch, time: number): LoadLaunch {
  return {
    ...launch,
    steps: launch.steps
      .filter(({ start }) => start < time)
      .map((step) => ({ ...step, end: Math.min(step.end, time) })),
    requests: launch.requests.filter(({ end }) => end <= time),
    length: Math.min(launch.length, time),
  };
}

/** The same sums as `LoadResult` of the real load test. */
export function measure(requests: LoadRequest[], length: number): Measure {
  const times = requests.map(({ time }) => time).sort((one, other) => one - other);
  return {
    requests: requests.length,
    failures: requests.filter(({ hasFailed }) => hasFailed).length,
    perSecond: length > 0 ? requests.length / (length / 1000) : 0,
    median: times[Math.floor(times.length / 2)] ?? 0,
    percentile95: times[Math.floor(times.length * 0.95)] ?? 0,
  };
}

/** The requests that were answered in a part of the launch. */
export function within(requests: LoadRequest[], start: number, end: number): LoadRequest[] {
  return requests.filter((request) => request.end > start && request.end <= end);
}

export function measuredSteps({ steps, requests, settings }: LoadLaunch): MeasuredStep[] {
  const full = settings.load.seconds * 1000;
  let first: Measure | undefined;
  return steps.map((step): MeasuredStep => {
    const measured = measure(within(requests, step.start, step.end), step.end - step.start);
    first ??= measured;
    let state: StepState = "held";
    if (step.end - step.start < full) state = "stopped";
    else if (measured.failures > MOST_FAILED * measured.requests) state = "failing";
    else if (measured.percentile95 > MOST_SLOWER * first.percentile95) state = "slow";
    return { ...step, ...measured, state };
  });
}

/** What the page and the report say about the launch. */
export function loadVerdict(launch: LoadLaunch, { texts, format }: Language): string {
  const { load } = texts.launcher;
  const stopped = (result: string) => load.stoppedAfter(result, format.duration(launch.length));
  const isStopped = launch.length < launch.planned;
  if (launch.kind === "load") {
    const { requests, failures } = measure(launch.requests, launch.length);
    const result =
      requests === 0
        ? load.noAnswer
        : failures === 0
          ? load.noFailure
          : load.failures(format.number(failures), format.number(requests));
    return isStopped ? stopped(result) : result;
  }
  const steps = measuredSteps(launch).filter(({ state }) => state !== "stopped");
  if (steps.length === 0) return load.stoppedAtOnce;
  const broken = steps.findIndex(({ state }) => state !== "held");
  const held = steps[broken === -1 ? steps.length - 1 : broken - 1];
  const result = held
    ? load.held(held.visitors)
    : load.notHeld(steps[0]?.visitors ?? 0);
  return isStopped ? stopped(result) : result;
}
