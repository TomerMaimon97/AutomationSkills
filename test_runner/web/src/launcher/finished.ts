import type { Launch } from "./launch";
import { count, type Slot } from "./schedule";

export const DEMO = "Demo: launches are simulated";

/** A launch that is over, or was stopped. */
export interface FinishedLaunch extends Launch {
  /** The tests that finished. */
  slots: Slot[];
  length: number;
}

/** What the page and the test report say about the launch. */
export function verdict({ slots, schedule }: FinishedLaunch): string {
  if (slots.length < schedule.slots.length) {
    return `Stopped after ${slots.length} of ${schedule.slots.length} tests`;
  }
  const { failed = 0, broken = 0 } = count(slots);
  const failures = failed + broken;
  if (failures === 0) return "No test failed";
  return failures === 1 ? "1 test failed" : `${failures} tests failed`;
}
