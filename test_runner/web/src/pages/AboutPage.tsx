import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { BriefcaseBusiness, Download, GraduationCap, UserRound, Wrench } from "lucide-react";

import "../about/about.css";
import { Experience } from "../about/Experience";
import { EMAIL, GITHUB, LINKEDIN } from "../about/profile";
import { SkillExplorer } from "../about/SkillExplorer";
import { skillNamed } from "../about/skills";
import { useFilters } from "../api/useFilters";
import { CountUp } from "../components/CountUp";
import { FileLink } from "../components/FileLink";
import { useLanguage } from "../language/Language";
import { Sections } from "../sections/Sections";

const SKILL = "skill";
const SECTIONS = [
  { id: "profile", icon: UserRound },
  { id: "skills", icon: Wrench },
  { id: "experience", icon: BriefcaseBusiness },
  { id: "background", icon: GraduationCap },
] as const;

/** Tomer's CV, where each skill shows its proof. The address keeps the chosen skill. */
export function AboutPage() {
  const { params, change } = useFilters();
  const { about, common } = useLanguage().texts;
  const skill = skillNamed(params.get(SKILL));
  return (
    <Sections label={common.sectionsOfThisPage}
      items={SECTIONS.map((section) => ({ ...section, label: about.sections[section.id] }))}
    >
      <Profile />
      <SkillExplorer chosen={skill} onChoose={({ id }) => change(SKILL, id)} />
      <Experience skill={skill} />
      <section id="background" className="story-section" tabIndex={-1}>
        <VStack gap={4}>
          <Heading level={2}>{about.sections.background}</Heading>
          <div className="background">
            {Object.values(about.background).map(({ title, ...lines }) => (
              <VStack key={title} gap={2}>
                <Heading level={3}>{title}</Heading>
                <ul>
                  {Object.values(lines).filter(Boolean).map((line) => (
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

function Profile() {
  const { about } = useLanguage().texts;
  return (
    <section id="profile" className="story-section introduction about-profile" tabIndex={-1}>
      <VStack gap={5}>
        <VStack gap={2}>
          <Heading level={1} className="headline">
            {about.name}
          </Heading>
          <Text type="large" className="about-title">{about.title}</Text>
        </VStack>
        <Text as="p" color="secondary" className="intro">
          {about.intro}
        </Text>
        <HStack gap={2} wrap="wrap">
          <Button
            label={about.downloadCv}
            variant="primary"
            icon={<Icon icon={Download} size="sm" />}
            href={about.cv}
            as={FileLink}
          />
          <Button label={about.email} href={`mailto:${EMAIL}`} />
          <Button label="LinkedIn" href={LINKEDIN} />
          <Button label="GitHub" href={GITHUB} />
        </HStack>
      </VStack>
      <dl className="figures about-figures">
        {Object.entries(about.figures).map(([id, { name, value, note }]) => (
          <div key={name}>
            <dt>{name}</dt>
            {/* A year is no amount, so it does not count up. */}
            <dd className="figure">{id === "since" ? value : <CountUp text={value} />}</dd>
            <dd>
              <Text color="secondary">{note}</Text>
            </dd>
          </div>
        ))}
      </dl>
    </section>
  );
}
