import { useEffect, useRef, useState } from "react";

const TIME = 700;

/** A text such as "72%" or "40 of 52". Its first number counts from the one shown before. */
export function CountUp({ text }: { text: string }) {
  const target = Number(/\d+/.exec(text)?.[0] ?? 0);
  const [shown, setShown] = useState(() =>
    window.matchMedia("(prefers-reduced-motion: reduce)").matches ? target : 0,
  );
  const last = useRef(shown);
  useEffect(() => {
    const from = last.current;
    const isStill = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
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
  }, [target]);
  return text.replace(/\d+/, String(shown));
}
