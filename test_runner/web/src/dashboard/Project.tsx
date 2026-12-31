import {
  Accessibility,
  AppWindow,
  Braces,
  Gauge,
  Route,
  ShieldAlert,
} from "lucide-react";

import { folder } from "../about/profile";
import { Cards } from "../components/Cards";
import { useLanguage } from "../language/Language";
import { Section } from "./Section";

const KINDS = [
  {
    icon: AppWindow,
    id: "ui",
    href: folder("tests/ui"),
  },
  {
    icon: Braces,
    id: "api",
    href: folder("tests/api"),
  },
  {
    icon: Route,
    id: "e2e",
    href: folder("tests/e2e"),
  },
  {
    icon: Accessibility,
    id: "accessibility",
    href: folder("tests/accessibility"),
  },
  {
    icon: ShieldAlert,
    id: "security",
    href: folder("tests/cs"),
  },
  {
    icon: Gauge,
    id: "load",
    href: folder("tests/stress"),
  },
] as const;

/** What the tests of the project do. */
export function Project() {
  const { project } = useLanguage().texts.dashboard;
  return (
    <Section
      id="project"
      title={project.title}
      text={project.text}
    >
      <Cards items={KINDS.map((kind) => ({ ...kind, ...project.kinds[kind.id] }))} />
    </Section>
  );
}
