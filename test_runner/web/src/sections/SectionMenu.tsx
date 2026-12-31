import { Icon } from "@astryxdesign/core/Icon";
import type { LucideIcon } from "lucide-react";
import { useEffect, useRef, type CSSProperties, type MouseEvent } from "react";

import { useCurrentSection } from "./useCurrentSection";

export interface SectionItem {
  /** Of the element that the menu scrolls to. */
  id: string;
  label: string;
  icon: LucideIcon;
}

/** The sections of a page: on a card beside them, or in a row above them on a narrow screen. */
export function SectionMenu({ label, items }: { label: string; items: SectionItem[] }) {
  const menu = useRef<HTMLElement>(null);
  const { current, goTo } = useCurrentSection(items.map(({ id }) => id));

  // In a row, the current section can be out of sight.
  useEffect(() => {
    const row = menu.current;
    const link = row?.querySelector<HTMLElement>("[aria-current]");
    if (!row || !link) return;
    const { offsetLeft, offsetWidth } = link;
    const isRightToLeft = getComputedStyle(row).direction === "rtl";
    row.scrollTo({
      left: isRightToLeft
        ? offsetLeft + 2 * offsetWidth - row.clientWidth
        : offsetLeft - offsetWidth,
    });
  }, [current]);

  const choose = (event: MouseEvent, id: string) => {
    // Another tab or window is the browser's work.
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    goTo(id);
  };
  return (
    <nav
      ref={menu}
      className="section-menu sliding"
      aria-label={label}
      style={{ "--count": items.length } as CSSProperties}
    >
      <ul>
        {items.map(({ id, label: name, icon }) => (
          <li key={id}>
            <a
              href={`#${encodeURIComponent(id)}`}
              aria-current={id === current ? "location" : undefined}
              onClick={(event) => choose(event, id)}
            >
              <Icon icon={icon} size="sm" color="inherit" />
              <span>{name}</span>
            </a>
          </li>
        ))}
      </ul>
    </nav>
  );
}
