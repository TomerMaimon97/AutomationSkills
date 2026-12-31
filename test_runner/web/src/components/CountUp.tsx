import { useEffect, useLayoutEffect, useRef, useState } from "react";

import { useSeen } from "./useSeen";
import { LESS_MOTION } from "./useSteps";

const TIME = 900;
const NUMBER = /\d[\d,]*/;

/**
 * A text such as "72%" or "1,000+". Its first number counts from the one shown before, once people
 * can see it. Until then it is complete, for screen readers and for whoever prints the page.
 */
export function CountUp({ text }: { text: string }) {
  const found = NUMBER.exec(text)?.[0] ?? "0";
  const target = Number(found.replaceAll(",", ""));
  const { ref, isSeen } = useSeen<HTMLSpanElement>();
  const [shown, setShown] = useState(target);
  const last = useRef(0);

  // Before the first picture, so that nobody sees the number jump back to 0.
  useLayoutEffect(() => {
    const top = ref.current?.getBoundingClientRect().top ?? Infinity;
    if (top < window.innerHeight && !window.matchMedia(LESS_MOTION).matches) setShown(0);
  }, [ref]);

  useEffect(() => {
    if (!isSeen) return;
    const from = last.current;
    const isStill = window.matchMedia(LESS_MOTION).matches;
    const start = performance.now();
    let frame = 0;
    const count = (now: number) => {
      const share = isStill ? 1 : Math.min(1, Math.max(0, now - start) / TIME);
      last.current = Math.round(from + (target - from) * (1 - (1 - share) ** 3));
      setShown(last.current);
      if (share < 1) frame = requestAnimationFrame(count);
    };
    frame = requestAnimationFrame(count);
    return () => cancelAnimationFrame(frame);
  }, [target, isSeen]);

  const number = isSeen || shown === 0 ? shown : target;
  const written = found.includes(",") ? number.toLocaleString("en-US") : String(number);
  return <span ref={ref}>{text.replace(NUMBER, written)}</span>;
}
