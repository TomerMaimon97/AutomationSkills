import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { Download } from "lucide-react";

import { CV, FIGURES, folder, JOBS } from "../about/profile";
import { useSite } from "../api/site";
import { FileLink } from "../components/FileLink";
import { Section } from "./Section";

/** Each opens the skill on the page about Tomer, or its tests where that page has no such skill. */
const SKILLS = [
  {
    name: "OOP and design patterns",
    href: "/about?skill=oop",
    text: "Pages, checks and tools are classes with one job each.",
  },
  {
    name: "Test infrastructure",
    href: "/about?skill=infrastructure",
    text: "One framework tests three sites in several environments, and two options choose them.",
  },
  {
    name: "APIs and databases",
    href: "/about?skill=api",
    text: "Tests check the answers and access rules of two APIs, and this website keeps its records in PostgreSQL.",
  },
  {
    name: "Security testing",
    href: folder("tests/cs"),
    text: "Penetration tests and an OWASP ZAP scan, run on private copies.",
  },
  {
    name: "Python and TypeScript",
    href: "/about?skill=python",
    text: "Strictly typed Python for the tests and the server, TypeScript for this website.",
  },
  {
    name: "AI agents",
    href: "/about?skill=ai-agents",
    text: "Claude agents help plan, write and review tests, under written rules.",
  },
];

/** Who Tomer is, and which skills this project shows. */
export function Creator() {
  const { onSite } = useSite();
  return (
    <Section
      id="tomer"
      title="Who built this"
      text="Tomer Maimon, test automation and infrastructure engineer."
    >
      <div className="creator">
        <VStack gap={5}>
          <VStack gap={3}>
            <Text as="p" type="large" weight="normal">
              Tomer builds test frameworks from the ground up, makes existing ones faster and more
              reliable, and brings AI agents into the daily work of testing. That work began in
              2023, and covers web, mobile, voice and blockchain systems.
            </Text>
            <Text as="p" color="secondary">
              Tomer designed this project and wrote code for it, with Claude as an assistant. It
              shows in the open how Tomer works.
            </Text>
          </VStack>
          <ul className="companies" aria-label="Companies Tomer worked for">
            {JOBS.map(({ company, logo }) => (
              <li key={company}>
                <img src={logo} alt="" width={32} height={32} />
                <Text weight="medium">{company}</Text>
              </li>
            ))}
          </ul>
          <HStack gap={2} wrap="wrap">
            <Button label="See the full career" href={onSite("/about")} />
            <Button
              label="Download CV"
              icon={<Icon icon={Download} size="sm" />}
              href={CV}
              as={FileLink}
            />
          </HStack>
        </VStack>
        <dl className="figures creator-figures">
          {FIGURES.map(({ name, value, note }) => (
            <div key={name}>
              <dt>{name}</dt>
              <dd className="figure">{value}</dd>
              <dd>
                <Text color="secondary">{note}</Text>
              </dd>
            </div>
          ))}
        </dl>
      </div>
      <VStack gap={3}>
        <Heading level={3}>Skills this project shows</Heading>
        <ul className="results">
          {SKILLS.map(({ name, href, text }) => (
            <li key={name} className="shown-skill">
              <Link color="primary" weight="medium" href={href}>
                {name}
              </Link>
              <Text color="secondary">{text}</Text>
            </li>
          ))}
        </ul>
      </VStack>
    </Section>
  );
}
