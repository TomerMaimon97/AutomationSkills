import { Outline } from "@astryxdesign/core/Outline";
import { useEffect, useRef } from "react";

const ITEMS = [
  { id: "overview", label: "Overview", level: 2 },
  { id: "benefits", label: "Benefits", level: 2 },
  { id: "coverage", label: "Coverage", level: 2 },
  { id: "bugs", label: "Bugs", level: 2 },
  { id: "runs", label: "Runs", level: 2 },
  { id: "how-it-works", label: "How it works", level: 2 },
];

/** The sections of the dashboard: beside them, or in a row above them on a narrow screen. */
export function SectionMenu() {
  const menu = useRef<HTMLElement>(null);

  // The sections load after the page, too late for the browser to go to the one in the address.
  useEffect(() => {
    const id = window.location.hash.slice(1);
    if (ITEMS.some((item) => item.id === id)) document.getElementById(id)?.scrollIntoView();
  }, []);

  // In a row, the current section can be out of sight.
  const reveal = (id: string) => {
    const link = menu.current?.querySelector<HTMLElement>(`[href="#${id}"]`);
    if (link) menu.current?.scrollTo({ left: link.offsetLeft - link.offsetWidth });
  };
  return (
    <Outline
      ref={menu}
      className="section-menu"
      label="Sections of the dashboard"
      items={ITEMS}
      onActiveIdChange={reveal}
    />
  );
}
