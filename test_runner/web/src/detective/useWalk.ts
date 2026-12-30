import { useEffect, useState, useSyncExternalStore, type RefObject } from "react";

import type { Pose } from "./Owl";
import { halt, placeOf, put, putInside, roomOf } from "./place";

const PIXELS_PER_SECOND = 60;
const SHORTEST_WALK = 80;

function onVisibility(notify: () => void) {
  document.addEventListener("visibilitychange", notify);
  return () => document.removeEventListener("visibilitychange", notify);
}

/** Somewhere else on the floor, or nowhere when the window is too small for a walk. */
function somewhere(from: number, room: number): number {
  const places = [Math.random() * room, 0, room];
  return places.find((place) => Math.abs(place - from) >= SHORTEST_WALK) ?? from;
}

/**
 * Lets the owl walk along the floor, with rests. It stays where it is while it may not move,
 * and sets off after `patience` milliseconds.
 */
export function useWalk(
  owl: RefObject<HTMLElement | null>,
  mayMove: boolean,
  patience: number,
  turn: (facesLeft: boolean) => void,
): Pose {
  const isVisible = useSyncExternalStore(onVisibility, () => !document.hidden);
  const [pose, setPose] = useState<Pose>("rest");
  const isMoving = mayMove && isVisible;

  useEffect(() => {
    const element = owl.current;
    if (!element) return;
    const fit = () => putInside(element, "--walked", placeOf(element, "--walked"));
    window.addEventListener("resize", fit);
    return () => window.removeEventListener("resize", fit);
  }, [owl]);

  useEffect(() => {
    const element = owl.current;
    if (!element || !isMoving) return;
    let walk: Animation | undefined;
    let timer = 0;

    const rest = (next: Pose, time = 1200 + Math.random() * 2300) => {
      setPose(next);
      timer = window.setTimeout(start, time);
    };
    const start = () => {
      const from = placeOf(element, "--walked");
      const to = somewhere(from, roomOf(element, "--walked"));
      if (to === from) return rest("inspect");
      turn(to > from);
      setPose("walk");
      walk = element.animate(
        { "--walked": [`${from}px`, `${to}px`] },
        { duration: (1000 * Math.abs(to - from)) / PIXELS_PER_SECOND },
      );
      walk.onfinish = () => {
        walk = undefined;
        put(element, "--walked", to);
        rest(Math.random() < 0.6 ? "inspect" : "rest");
      };
    };
    rest("rest", patience);

    return () => {
      window.clearTimeout(timer);
      if (walk) halt(element, "--walked", walk);
      setPose("rest");
    };
  }, [owl, isMoving, patience, turn]);

  return pose;
}
