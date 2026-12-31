import type { Language } from "../language/languages";
import type { Launch } from "./launch";
import { count, type Slot } from "./schedule";

/** A launch that is over, or was stopped. */
export interface FinishedLaunch extends Launch {
  /** The tests that finished. */
  slots: Slot[];
  length: number;
}

/** What the page and the test report say about the launch. */
export function verdict({ slots, schedule }: FinishedLaunch, { texts }: Language): string {
  const { summary } = texts.launcher;
  if (slots.length < schedule.slots.length) {
    return summary.stopped(slots.length, schedule.slots.length);
  }
  const { failed = 0, broken = 0 } = count(slots);
  const failures = failed + broken;
  if (failures === 0) return summary.noneFailed;
  return summary.failed(failures);
}
