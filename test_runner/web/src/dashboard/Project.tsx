import { folder } from "../about/profile";
import { useLanguage } from "../language/Language";
import { KindTiles } from "./kinds/KindTiles";
import { Section } from "./Section";

const KINDS = [
  {
    id: "ui",
    href: folder("tests/ui"),
  },
  {
    id: "api",
    href: folder("tests/api"),
  },
  {
    id: "e2e",
    href: folder("tests/e2e"),
  },
  {
    id: "accessibility",
    href: folder("tests/accessibility"),
  },
  {
    id: "security",
    href: folder("tests/cs"),
  },
  {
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
      <KindTiles items={KINDS} />
    </Section>
  );
}
