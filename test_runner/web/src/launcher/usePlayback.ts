import { useEffect, useState } from "react";

const PREPARE = 2200;
const COLLECT = 1600;
const REPORTS = 1800;
/** A long launch is played faster, so that nobody waits longer than this for it. */
const LONGEST = 32_000;
const TICK = 80;

/** Milliseconds since the launch, a few times a second. A hidden tab catches up when shown. */
function useClock(): number {
  const [now, setNow] = useState(0);
  useEffect(() => {
    const start = performance.now();
    const timer = setInterval(() => setNow(performance.now() - start), TICK);
    return () => clearInterval(timer);
  }, []);
  return now;
}

export interface Playback {
  /** The position in the stages: prepare, collect, run and report. */
  stage: number;
  /** The moment of the launch that is shown, in milliseconds. */
  time: number;
  isOver: boolean;
}

/** Where a launch of this length is now. */
export function usePlayback(length: number): Playback {
  const now = useClock();
  const speed = Math.max(1, length / LONGEST);
  const started = PREPARE + COLLECT;
  const ended = started + length / speed;
  return {
    stage: now < PREPARE ? 0 : now < started ? 1 : now < ended ? 2 : 3,
    time: Math.min(length, Math.max(0, (now - started) * speed)),
    isOver: now >= ended + REPORTS,
  };
}
