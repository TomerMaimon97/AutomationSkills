import type { ResultStatus } from "../api/client";
import type { LaunchResult } from "./launch";

/** One test on one worker. Times are milliseconds since the first test started. */
export interface Slot {
  result: LaunchResult;
  worker: number;
  start: number;
  end: number;
}

export interface Schedule {
  /** In the order in which they finish. */
  slots: Slot[];
  workers: number;
  length: number;
}

/** Gives each test to the worker that is free first, as pytest does with several workers. */
export function schedule(results: LaunchResult[], most: number): Schedule {
  const workers = Math.max(1, Math.min(most, results.length));
  const free = Array.from({ length: workers }, () => 0);
  // In the order of the files, and not with the failures first.
  const ordered = results.toSorted((one, other) => one.test.localeCompare(other.test));
  const slots = ordered.map((result): Slot => {
    const start = Math.min(...free);
    const worker = free.indexOf(start);
    const end = start + result.duration_ms;
    free[worker] = end;
    return { result, worker, start, end };
  });
  slots.sort((one, other) => one.end - other.end);
  return { slots, workers, length: Math.max(...free) };
}

export function count(slots: Slot[]): Partial<Record<ResultStatus, number>> {
  const counts: Partial<Record<ResultStatus, number>> = {};
  for (const { result } of slots) counts[result.status] = (counts[result.status] ?? 0) + 1;
  return counts;
}
