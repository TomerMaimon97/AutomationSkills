import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { BriefcaseBusiness, Download, GraduationCap, UserRound, Wrench } from "lucide-react";
import type { ComponentProps } from "react";

import "../about/about.css";
import { Experience } from "../about/Experience";
import { BACKGROUND, CV, EMAIL, FIGURES, GITHUB, LINKEDIN } from "../about/profile";
import { SkillExplorer } from "../about/SkillExplorer";
import { skillNamed } from "../about/skills";
import { useFilters } from "../api/useFilters";
import { Sections } from "../sections/Sections";

const SKILL = "skill";
const SECTIONS = [
  { id: "profile", label: "Profile", icon: UserRound },
  { id: "skills", label: "Skills", icon: Wrench },
  { id: "experience", label: "Experience", icon: BriefcaseBusiness },
  { id: "background", label: "Background", icon: GraduationCap },
];

/** Tomer's CV, where each skill shows its proof. The address keeps the chosen skill. */
export function AboutPage() {
  const { params, change } = useFilters();
  const skill = skillNamed(params.get(SKILL));
  return (
    <Sections label="Sections of this page" items={SECTIONS}>
      <Profile />
      <SkillExplorer chosen={skill} onChoose={({ id }) => change(SKILL, id)} />
      <Experience skill={skill} />
      <section id="background" className="story-section" tabIndex={-1}>
        <VStack gap={4}>
          <Heading level={2}>Background</Heading>
          <div className="background">
            {BACKGROUND.map(({ title, lines }) => (
              <VStack key={title} gap={2}>
                <Heading level={3}>{title}</Heading>
                <ul>
                  {lines.map((line) => (
                    <li key={line}>
                      <Text color="secondary">{line}</Text>
                    </li>
                  ))}
                </ul>
              </VStack>
            ))}
          </div>
        </VStack>
      </section>
    </Sections>
  );
}

/** A file, which the router would take for a page of the website. */
function FileLink(props: ComponentProps<"a">) {
  return <a {...props} download />;
}

function Profile() {
  return (
    <section id="profile" className="story-section introduction" tabIndex={-1}>
      <VStack gap={5}>
        <VStack gap={2}>
          <Heading level={1} className="headline">
            Tomer Maimon
          </Heading>
          <Text type="large">Test automation and infrastructure engineer</Text>
        </VStack>
        <Text as="p" color="secondary" className="intro">
          Tomer builds test frameworks from the ground up, makes existing ones faster and more
          reliable, and brings AI agents into the daily work of testing, for web, mobile, voice and
          blockchain systems.
        </Text>
        <HStack gap={2} wrap="wrap">
          <Button
            label="Download CV"
            variant="primary"
            icon={<Icon icon={Download} size="sm" />}
            href={CV}
            as={FileLink}
          />
          <Button label="Email" href={`mailto:${EMAIL}`} />
          <Button label="LinkedIn" href={LINKEDIN} />
          <Button label="GitHub" href={GITHUB} />
        </HStack>
      </VStack>
      <dl className="figures about-figures">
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
    </section>
  );
}
