import { useEffect, useRef, useState, type PointerEvent, type RefObject } from "react";

import { halt, placeOf, put, putInside } from "./place";

/** What happens to an owl that was picked up. */
export type Carried = "held" | "fall" | "land";

/** A shorter move is a click. */
const SHORTEST_DRAG = 6;
/** In pixels per second, per second. */
const GRAVITY = 2600;
const LANDING = 900;
const DOWN = "cubic-bezier(0.333, 0, 0.667, 0.333)";
const UP = "cubic-bezier(0.333, 0.667, 0.667, 1)";

interface Grip {
  x: number;
  y: number;
  walked: number;
  height: number;
}

function secondsToFall(height: number): number {
  return Math.sqrt((2 * height) / GRAVITY);
}

/** A fall and one small bounce. */
function drop(element: HTMLElement, height: number): Animation {
  const bounce = Math.min(height / 8, 36);
  const [fall, hop] = [secondsToFall(height), secondsToFall(bounce)];
  const all = fall + 2 * hop;
  return element.animate(
    [
      { "--height": `${height}px`, easing: DOWN },
      { "--height": "0px", easing: UP, offset: fall / all },
      { "--height": `${bounce}px`, easing: DOWN, offset: (fall + hop) / all },
      { "--height": "0px" },
    ],
    { duration: 1000 * all },
  );
}

/** A link that was under the owl would otherwise be dragged along instead of it. */
function refuse(event: Event) {
  event.preventDefault();
}

/** Lets the visitor pick the owl up and drop it. With `isCalm` it is back on the floor at once. */
export function useCarry(
  owl: RefObject<HTMLElement | null>,
  isCalm: boolean,
  turn: (facesLeft: boolean) => void,
) {
  const [carried, setCarried] = useState<Carried | null>(null);
  const grip = useRef<Grip | null>(null);
  const fall = useRef<Animation | null>(null);
  const timer = useRef(0);
  const wasDragged = useRef(false);

  useEffect(
    () => () => {
      window.clearTimeout(timer.current);
      fall.current?.cancel();
      window.removeEventListener("dragstart", refuse);
    },
    [],
  );

  const lift = () => {
    window.clearTimeout(timer.current);
    wasDragged.current = true;
    setCarried("held");
  };

  const onPointerDown = (event: PointerEvent<HTMLElement>) => {
    const element = owl.current;
    if (!element || event.button !== 0 || !event.isPrimary) return;
    event.currentTarget.setPointerCapture(event.pointerId);
    window.addEventListener("dragstart", refuse);
    wasDragged.current = false;
    if (fall.current) {
      // Caught in the air.
      halt(element, "--height", fall.current);
      fall.current = null;
      lift();
    }
    grip.current = {
      x: event.clientX,
      y: event.clientY,
      walked: placeOf(element, "--walked"),
      height: placeOf(element, "--height"),
    };
  };

  const onPointerMove = (event: PointerEvent<HTMLElement>) => {
    const element = owl.current;
    const from = grip.current;
    if (!element || !from) return;
    const [right, down] = [event.clientX - from.x, event.clientY - from.y];
    if (!wasDragged.current) {
      if (Math.hypot(right, down) < SHORTEST_DRAG) return;
      lift();
    }
    if (Math.abs(event.movementX) > 1) turn(event.movementX < 0);
    putInside(element, "--walked", from.walked - right);
    putInside(element, "--height", from.height - down);
  };

  const land = () => {
    fall.current = null;
    setCarried("land");
    timer.current = window.setTimeout(() => setCarried(null), LANDING);
  };

  // The end of the capture is also the end of a drag that the browser breaks off.
  const onLostPointerCapture = () => {
    const element = owl.current;
    const isHeld = grip.current && wasDragged.current;
    grip.current = null;
    window.removeEventListener("dragstart", refuse);
    if (!element || !isHeld) return;
    const height = placeOf(element, "--height");
    put(element, "--height", 0);
    if (isCalm || height < 1) return setCarried(null);
    setCarried("fall");
    fall.current = drop(element, height);
    fall.current.onfinish = land;
  };

  return {
    carried,
    /** Whether a click only ended a drag. A click by keyboard never does. */
    endedDrag: (clicks: number) => clicks > 0 && wasDragged.current,
    handlers: { onPointerDown, onPointerMove, onLostPointerCapture },
  };
}
