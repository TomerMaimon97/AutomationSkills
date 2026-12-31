import { useEffect, useState } from "react";

export const LESS_MOTION = "(prefers-reduced-motion: reduce)";

export interface Steps {
  /** The number of the step that is shown, from 0. */
  index: number;
  isPlaying: boolean;
  isLast: boolean;
  /** Show one step and stop there. */
  show: (index: number) => void;
  /** Play from one of the steps. */
  play: (index: number) => void;
  pause: () => void;
}

/**
 * Plays steps one after another while people can see them, and stops at the last one. Visitors who
 * ask for less motion start at the step in `still`, and play it only when they want to.
 */
export function useSteps(props: { times: readonly number[]; isVisible: boolean; still: number }): Steps {
  const { times, isVisible, still } = props;
  const [{ index, isPlaying }, setNow] = useState(() => {
    const isStill = window.matchMedia(LESS_MOTION).matches;
    return { index: isStill ? still : 0, isPlaying: !isStill };
  });
  const isLast = index === times.length - 1;
  const time = times[index];
  useEffect(() => {
    if (!isPlaying || !isVisible) return;
    const timer = setTimeout(
      () => setNow(isLast ? { index, isPlaying: false } : { index: index + 1, isPlaying }),
      time,
    );
    return () => clearTimeout(timer);
  }, [index, isPlaying, isLast, isVisible, time]);
  return {
    index,
    isPlaying,
    isLast,
    show: (next) => setNow({ index: next, isPlaying: false }),
    play: (from) => setNow({ index: from, isPlaying: true }),
    pause: () => setNow({ index, isPlaying: false }),
  };
}
