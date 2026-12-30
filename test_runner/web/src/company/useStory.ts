import { useEffect, useState } from "react";

import { STORIES, type Step, type Story } from "./stories";

/** Long enough to read a step and what it carries. */
const STEP_TIME = 5000;
export const LESS_MOTION = "(prefers-reduced-motion: reduce)";

export interface Playing {
  story: Story;
  /** The number of the step that is shown, from 0. */
  index: number;
  step: Step;
  isPlaying: boolean;
  isLast: boolean;
  /** Show one step and stop there. */
  show: (index: number) => void;
  /** Play a story from one of its steps. */
  play: (story: Story, index: number) => void;
  pause: () => void;
}

/** Plays a story step by step while people can see it, and stops at its end. */
export function useStory(isVisible: boolean): Playing {
  const [now, setNow] = useState(() => ({
    story: STORIES[0] as Story,
    index: 0,
    isPlaying: !window.matchMedia(LESS_MOTION).matches,
  }));
  const { story, index, isPlaying } = now;
  const isLast = index === story.steps.length - 1;
  useEffect(() => {
    if (!isPlaying || !isVisible) return;
    const timer = setTimeout(
      () => setNow(isLast ? { story, index, isPlaying: false } : { story, index: index + 1, isPlaying }),
      STEP_TIME,
    );
    return () => clearTimeout(timer);
  }, [story, index, isPlaying, isLast, isVisible]);
  return {
    ...now,
    step: story.steps[index] as Step,
    isLast,
    show: (next) => setNow({ story, index: next, isPlaying: false }),
    play: (next, from) => setNow({ story: next, index: from, isPlaying: true }),
    pause: () => setNow({ ...now, isPlaying: false }),
  };
}
