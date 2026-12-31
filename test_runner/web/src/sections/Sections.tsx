import { useRef, type ReactNode } from "react";

import { SectionMenu, type SectionItem } from "./SectionMenu";
import "./sections.css";
import { useSectionSlide } from "./useSectionSlide";

interface SectionsProps {
  /** Names the menu for screen readers. */
  label: string;
  /** In the order of the page. Empty while the page loads. */
  items: SectionItem[];
  /** For a list of short sections, which then keep their own height instead of filling the window. */
  compact?: boolean;
  children: ReactNode;
}

/** A page of several sections, with a menu that stays in view and follows them. */
export function Sections({ label, items, compact = false, children }: SectionsProps) {
  const story = useRef<HTMLDivElement>(null);
  useSectionSlide(story, !compact);
  return (
    <div ref={story} className={compact ? "story compact" : "story"}>
      <div className="story-menu">
        {items.length > 0 && <SectionMenu label={label} items={items} />}
      </div>
      <div className="story-sections">{children}</div>
    </div>
  );
}
