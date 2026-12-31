import { useEffect, useRef, useState } from "react";

/** The line that a step has to reach, as a share of the height of the window. */
const LINE = 0.5;

/** The last step of a list that reached the middle of the window. */
export function useReached<E extends HTMLElement>() {
  const ref = useRef<E>(null);
  const [reached, setReached] = useState(0);
  useEffect(() => {
    const follow = () => {
      const steps = [...(ref.current?.children ?? [])];
      const line = window.innerHeight * LINE;
      const passed = steps.filter((step) => step.getBoundingClientRect().top <= line).length;
      setReached(Math.max(0, passed - 1));
    };
    follow();
    window.addEventListener("scroll", follow, { passive: true });
    window.addEventListener("resize", follow);
    return () => {
      window.removeEventListener("scroll", follow);
      window.removeEventListener("resize", follow);
    };
  }, []);
  return { ref, reached };
}
