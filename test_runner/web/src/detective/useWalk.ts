import { useEffect, useState, useSyncExternalStore, type RefObject } from "react";

import type { Pose } from "./Owl";

const PIXELS_PER_SECOND = 48;
const SHORTEST_WALK = 80;
/** How far the owl has walked from the right corner. The styles read it too. */
const OFFSET = "--walked";

function onVisibility(notify: () => void) {
  document.addEventListener("visibilitychange", notify);
  return () => document.removeEventListener("visibilitychange", notify);
}

function offsetOf(element: HTMLElement): number {
  return parseFloat(element.style.getPropertyValue(OFFSET)) || 0;
}

function put(element: HTMLElement, offset: number) {
  element.style.setProperty(OFFSET, `${offset}px`);
}

/** How far it can walk, with the same margin on both sides. */
function roomOf(element: HTMLElement): number {
  const floor = element.parentElement?.clientWidth ?? 0;
  const margins = 2 * parseFloat(getComputedStyle(element).right);
  return Math.max(0, floor - element.offsetWidth - margins);
}

function shift(offset: number): Keyframe {
  return { transform: `translateX(${-offset}px)` };
}

/** Somewhere else on the floor, or nowhere when the window is too small for a walk. */
function somewhere(from: number, room: number): number {
  const places = [Math.random() * room, 0, room];
  return places.find((place) => Math.abs(place - from) >= SHORTEST_WALK) ?? from;
}

/** Lets the owl walk along the floor, with rests. It stays where it is while it may not move. */
export function useWalk(owl: RefObject<HTMLElement | null>, mayMove: boolean) {
  const isVisible = useSyncExternalStore(onVisibility, () => !document.hidden);
  const [pose, setPose] = useState<Pose>("rest");
  const [facesLeft, setFacesLeft] = useState(true);
  const isMoving = mayMove && isVisible;

  useEffect(() => {
    const element = owl.current;
    if (!element) return;
    const fit = () => put(element, Math.min(offsetOf(element), roomOf(element)));
    window.addEventListener("resize", fit);
    return () => window.removeEventListener("resize", fit);
  }, [owl]);

  useEffect(() => {
    const element = owl.current;
    if (!element || !isMoving) return;
    let walk: Animation | undefined;
    let timer = 0;

    const rest = (next: Pose, time = 2000 + Math.random() * 4000) => {
      setPose(next);
      timer = window.setTimeout(start, time);
    };
    const start = () => {
      const from = offsetOf(element);
      const to = somewhere(from, roomOf(element));
      if (to === from) return rest("inspect");
      setFacesLeft(to > from);
      setPose("walk");
      const duration = (1000 * Math.abs(to - from)) / PIXELS_PER_SECOND;
      walk = element.animate([shift(from), shift(to)], { duration });
      walk.onfinish = () => {
        walk = undefined;
        put(element, to);
        rest(Math.random() < 0.6 ? "inspect" : "rest");
      };
    };
    rest("rest", 1200);

    return () => {
      window.clearTimeout(timer);
      if (walk) {
        // Stop in place, halfway along.
        put(element, -new DOMMatrix(getComputedStyle(element).transform).m41);
        walk.cancel();
      }
      setPose("rest");
    };
  }, [owl, isMoving]);

  return { pose, facesLeft };
}
