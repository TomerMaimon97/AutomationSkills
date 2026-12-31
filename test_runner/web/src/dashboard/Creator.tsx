import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { Download } from "lucide-react";

import { folder, JOBS } from "../about/profile";
import { useSite } from "../api/site";
import { FileLink } from "../components/FileLink";
import { useLanguage } from "../language/Language";
import { Section } from "./Section";

/** Each opens the skill on the page about Tomer, or its tests where that page has no such skill. */
const SKILLS = [
  {
    id: "oop",
    href: "/about?skill=oop",
  },
  {
    id: "infrastructure",
    href: "/about?skill=infrastructure",
  },
  {
    id: "api",
    href: "/about?skill=api",
  },
  {
    id: "security",
    href: folder("tests/cs"),
  },
  {
    id: "python",
    href: "/about?skill=python",
  },
  {
    id: "agents",
    href: "/about?skill=ai-agents",
  },
] as const;

/** Who Tomer is, and which skills this project shows. */
export function Creator() {
  const { onSite } = useSite();
  const { about, dashboard } = useLanguage().texts;
  const { creator } = dashboard;
  return (
    <Section
      id="tomer"
      title={creator.title}
      text={creator.text}
    >
      <div className="creator">
        <VStack gap={5}>
          <VStack gap={3}>
            <Text as="p" type="large" weight="normal">
              {creator.work}
            </Text>
            <Text as="p" color="secondary">
              {creator.project}
            </Text>
          </VStack>
          <ul className="companies" aria-label={creator.companies}>
            {JOBS.map(({ company, logo }) => (
              <li key={company}>
                <img src={logo} alt="" width={32} height={32} />
                <Text weight="medium">{company}</Text>
              </li>
            ))}
          </ul>
          <HStack gap={2} wrap="wrap">
            <Button label={creator.career} href={onSite("/about")} />
            <Button
              label={about.downloadCv}
              icon={<Icon icon={Download} size="sm" />}
              href={about.cv}
              as={FileLink}
            />
          </HStack>
        </VStack>
        <dl className="figures creator-figures">
          {Object.values(about.figures).map(({ name, value, note }) => (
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
        <Heading level={3}>{creator.skillsTitle}</Heading>
        <ul className="results">
          {SKILLS.map(({ id, href }) => (
            <li key={id} className="shown-skill">
              <Link color="primary" weight="medium" href={href}>
                {creator.skills[id].name}
              </Link>
              <Text color="secondary">{creator.skills[id].text}</Text>
            </li>
          ))}
        </ul>
      </VStack>
    </Section>
  );
}
