import { Icon } from "@astryxdesign/core/Icon";
import { Outline } from "@astryxdesign/core/Outline";
import { Bug, CirclePlay, Gauge, PiggyBank, ShieldCheck, Workflow } from "lucide-react";
import { useEffect, useRef, useState } from "react";

const ITEMS = [
  { id: "overview", label: "Overview", level: 2, icon: Gauge },
  { id: "benefits", label: "Benefits", level: 2, icon: PiggyBank },
  { id: "coverage", label: "Coverage", level: 2, icon: ShieldCheck },
  { id: "bugs", label: "Bugs", level: 2, icon: Bug },
  { id: "runs", label: "Runs", level: 2, icon: CirclePlay },
  { id: "how-it-works", label: "How it works", level: 2, icon: Workflow },
];

/** The sections of the dashboard: on a card beside them, or in a row above them on a narrow screen. */
export function SectionMenu() {
  const menu = useRef<HTMLDivElement>(null);
  const [current, setCurrent] = useState("overview");

  // The sections load after the page, too late for the browser to go to the one in the address.
  useEffect(() => {
    const id = window.location.hash.slice(1);
    if (ITEMS.some((item) => item.id === id)) document.getElementById(id)?.scrollIntoView();
  }, []);

  const follow = (id: string) => {
    setCurrent(id);
    // In a row, the current section can be out of sight.
    const link = menu.current?.querySelector<HTMLElement>(`[href="#${id}"]`);
    if (link) menu.current?.scrollTo({ left: link.offsetLeft - link.offsetWidth });
  };
  return (
    <div ref={menu} className="section-card">
      <Outline
        className="section-menu"
        label="Sections of the dashboard"
        items={ITEMS}
        onActiveIdChange={follow}
      />
      {/* The outline takes only text, so its icons lie over it, each spaced by the same name. */}
      <ul className="section-icons" aria-hidden="true">
        {ITEMS.map(({ id, label, icon }) => (
          <li key={id} data-label={label} data-current={id === current || undefined}>
            <Icon icon={icon} size="sm" color="inherit" />
          </li>
        ))}
      </ul>
    </div>
  );
}
