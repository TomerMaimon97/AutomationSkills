import { useEffect, useRef, useState } from "react";

/** The longest that a smooth scroll takes. It ends without an event when there was no way to go. */
const LONGEST_SCROLL = 2500;
/** What a visitor does to scroll away while the page still moves to a section. */
const TAKEOVERS = ["wheel", "touchmove", "keydown"] as const;

/** The last section that reached the line below the header, where a chosen one comes to rest. */
function sectionInView(ids: string[]): string | undefined {
  const { scrollHeight } = document.documentElement;
  const isAtEnd = window.scrollY > 0 && window.innerHeight + window.scrollY >= scrollHeight - 2;
  if (isAtEnd) return ids.at(-1);
  const passed = ids.filter((id) => {
    const section = document.getElementById(id);
    if (!section) return false;
    const line = Number.parseFloat(getComputedStyle(section).scrollMarginTop);
    return section.getBoundingClientRect().top <= line + 1;
  });
  return passed.at(-1) ?? ids[0];
}

/** Follows the page, and scrolls it. A chosen section is the current one at once, not on arrival. */
export function useCurrentSection(ids: string[]) {
  const [current, setCurrent] = useState(ids[0]);
  const isTravelling = useRef(false);
  const timer = useRef(0);
  const key = ids.join(" ");

  useEffect(() => {
    const all = key.split(" ");
    const follow = () => {
      if (!isTravelling.current) setCurrent(sectionInView(all));
    };
    const arrive = () => {
      isTravelling.current = false;
      window.clearTimeout(timer.current);
    };
    // The sections load after the page, too late for the browser to go to the one in the address.
    const asked = decodeURIComponent(window.location.hash.slice(1));
    if (all.includes(asked)) document.getElementById(asked)?.scrollIntoView();
    follow();
    window.addEventListener("scroll", follow, { passive: true });
    window.addEventListener("resize", follow);
    window.addEventListener("scrollend", arrive);
    for (const name of TAKEOVERS) window.addEventListener(name, arrive, { passive: true });
    return () => {
      arrive();
      window.removeEventListener("scroll", follow);
      window.removeEventListener("resize", follow);
      window.removeEventListener("scrollend", arrive);
      for (const name of TAKEOVERS) window.removeEventListener(name, arrive);
    };
  }, [key]);

  const goTo = (id: string) => {
    const section = document.getElementById(id);
    if (!section) return;
    isTravelling.current = true;
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => (isTravelling.current = false), LONGEST_SCROLL);
    setCurrent(id);
    const isStill = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    section.scrollIntoView({ behavior: isStill ? "auto" : "smooth" });
    // The next Tab goes on inside the section.
    section.focus({ preventScroll: true });
    window.history.replaceState(window.history.state, "", `#${encodeURIComponent(id)}`);
  };
  return { current, goTo };
}
