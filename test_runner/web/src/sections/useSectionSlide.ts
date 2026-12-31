import { useEffect, type RefObject } from "react";

/** How long the page slides from one section to the next. */
const SLIDE = 450;
/** A touchpad goes on turning after the fingers left, which must not start a second slide. */
const REST = 250;
/** As far as about one turn of the wheel scrolls. */
const NEAR = 150;
const SECTION = ".story-section";

/** Where the page stands when this section rests under the header. */
function startOf(section: Element): number {
  const line = Number.parseFloat(getComputedStyle(section).scrollMarginTop);
  return window.scrollY + section.getBoundingClientRect().top - line;
}

/** Where the page stands when the end of this section is in view: its start, if it fits the window. */
function endOf(section: Element): number {
  const room = Number.parseFloat(getComputedStyle(section).scrollMarginTop) / 4;
  const end = window.scrollY + section.getBoundingClientRect().bottom - window.innerHeight + room;
  return Math.max(startOf(section), end);
}

/** The section under the header, and where the page should slide for this turn of the wheel. */
function destination(sections: Element[], isDown: boolean): number | undefined {
  const passed = sections.filter((section) => startOf(section) <= window.scrollY + 1);
  const current = passed.at(-1) ?? sections[0];
  if (!current) return undefined;
  const index = sections.indexOf(current);
  const { top, bottom } = current.getBoundingClientRect();
  if (isDown) {
    // More of this section waits below the window, so the page scrolls as usual.
    if (bottom > window.innerHeight + 1) return undefined;
    const next = sections[index + 1];
    return next && startOf(next);
  }
  const line = Number.parseFloat(getComputedStyle(current).scrollMarginTop);
  if (top >= line - 1) {
    const previous = sections[index - 1];
    return previous && endOf(previous);
  }
  // Its start is near, or it fits the window, so the page slides back to its start.
  const fits = bottom - top <= window.innerHeight - line;
  return fits || line - top < NEAR ? startOf(current) : undefined;
}

/** Whether something inside the page scrolls by itself under the pointer, such as a long list. */
function scrollsInside(target: EventTarget | null, story: Element): boolean {
  let element = target instanceof Element ? target : null;
  if (!element || !story.contains(element)) return true;
  for (; element && element !== story; element = element.parentElement) {
    const { overflowY } = getComputedStyle(element);
    const canScroll = overflowY === "auto" || overflowY === "scroll";
    if (canScroll && element.scrollHeight > element.clientHeight + 1) return true;
  }
  return false;
}

/**
 * Slides the page on to the next section when the wheel turns and nothing of the current one is
 * left to read, so that nobody scrolls through the empty room around a short section. Inside a
 * section longer than the window, and by keyboard, touch and scroll bar, the page scrolls as usual.
 */
export function useSectionSlide(story: RefObject<HTMLElement | null>, isOn: boolean) {
  useEffect(() => {
    const root = story.current;
    if (!isOn || !root) return;
    let frame = 0;
    let busyUntil = 0;

    const slideTo = (to: number) => {
      const from = window.scrollY;
      const started = performance.now();
      const isStill = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      const duration = isStill ? 0 : SLIDE;
      busyUntil = started + duration + REST;
      const step = (now: number) => {
        const part = duration ? Math.min(1, (now - started) / duration) : 1;
        const eased = 1 - (1 - part) ** 3;
        window.scrollTo({ top: from + (to - from) * eased, behavior: "instant" });
        if (part < 1) frame = requestAnimationFrame(step);
      };
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(step);
    };

    const turn = (event: WheelEvent) => {
      // Zooming, sideways scrolling and whatever a map or a list did with the wheel are not ours.
      if (event.defaultPrevented || event.ctrlKey || event.shiftKey) return;
      if (Math.abs(event.deltaY) <= Math.abs(event.deltaX)) return;
      if (scrollsInside(event.target, root)) return;
      if (performance.now() < busyUntil) {
        event.preventDefault();
        return;
      }
      const to = destination([...root.querySelectorAll(SECTION)], event.deltaY > 0);
      if (to === undefined) return;
      const { scrollHeight } = document.documentElement;
      const target = Math.min(to, scrollHeight - window.innerHeight);
      if (Math.abs(target - window.scrollY) < 2) return;
      event.preventDefault();
      slideTo(target);
    };

    window.addEventListener("wheel", turn, { passive: false });
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("wheel", turn);
    };
  }, [story, isOn]);
}
