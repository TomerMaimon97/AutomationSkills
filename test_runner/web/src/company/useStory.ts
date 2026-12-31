import { useState } from "react";

import { useSteps, type Steps } from "../components/useSteps";
import { STORIES, type Step, type Story } from "./stories";

/** Long enough to read a step and what it carries. */
const STEP_TIME = 5000;

export interface Playing extends Omit<Steps, "play"> {
  story: Story;
  step: Step;
  /** Play a story from one of its steps. */
  play: (story: Story, index: number) => void;
}

/** Plays a story step by step while people can see it, and stops at its end. */
export function useStory(isVisible: boolean): Playing {
  const [story, setStory] = useState(STORIES[0] as Story);
  const steps = useSteps({ times: story.steps.map(() => STEP_TIME), isVisible, still: 0 });
  return {
    ...steps,
    story,
    step: story.steps[steps.index] as Step,
    play: (next, from) => {
      setStory(next);
      steps.play(from);
    },
  };
}
