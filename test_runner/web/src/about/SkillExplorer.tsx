import { Heading } from "@astryxdesign/core/Heading";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VisuallyHidden } from "@astryxdesign/core/VisuallyHidden";
import { VStack } from "@astryxdesign/core/VStack";

import { useRef } from "react";

import "../components/chips.css";
import { useLanguage } from "../language/Language";
import type { Texts } from "../language/en";
import { jobsWith, SKILL_GROUPS, type Skill } from "./skills";

/** Pixels of the proof on the screen that are enough to notice it. */
const LEAST_SEEN = 160;

/** Every skill as a button, beside the jobs and the examples of the chosen one. */
export function SkillExplorer(props: { chosen: Skill; onChoose: (skill: Skill) => void }) {
  const { chosen, onChoose } = props;
  const { texts } = useLanguage();
  const { explorer, skillGroups, skills: names } = texts.about;
  const proof = useRef<HTMLDivElement>(null);
  const choose = (skill: Skill) => {
    onChoose(skill);
    // On a phone the proof is below the skills, and would change unseen.
    const top = proof.current?.getBoundingClientRect().top ?? 0;
    if (top < window.innerHeight - LEAST_SEEN) return;
    const isStill = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    proof.current?.scrollIntoView({ behavior: isStill ? "auto" : "smooth", block: "center" });
  };
  return (
    <section id="skills" className="story-section" tabIndex={-1}>
      <VStack gap={4}>
        <VStack gap={1}>
          <Heading level={2}>{explorer.title}</Heading>
          <Text as="p" color="secondary" className="intro">
            {explorer.intro}
          </Text>
        </VStack>
        <div className="skills">
          <VStack gap={5}>
            {SKILL_GROUPS.map(({ id, skills }) => (
              <div key={id} className="skill-group" role="group" aria-label={skillGroups[id]}>
                <Text color="secondary">{skillGroups[id]}</Text>
                <div className="chips">
                  {skills.map((skill) => (
                    <button
                      key={skill.id}
                      type="button"
                      className="chip"
                      aria-pressed={skill === chosen}
                      onClick={() => choose(skill)}
                    >
                      {names[skill.id]}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </VStack>
          <div ref={proof}>
            <Proof key={chosen.id} skill={chosen} />
          </div>
        </div>
        <div className="skill-group">
          <Text color="secondary">{explorer.alsoWorksWith}</Text>
          <Text>{explorer.others}</Text>
        </div>
        <div role="status">
          <VisuallyHidden>{summary(chosen, texts)}</VisuallyHidden>
        </div>
      </VStack>
    </section>
  );
}

/** For screen readers, because the proof changes away from the chosen button. */
function summary(skill: Skill, { about }: Texts): string {
  const jobs = jobsWith(skill).map(({ company }) => company);
  return about.explorer.summary(
    about.skills[skill.id],
    skill.isInEveryJob ?? false,
    jobs,
    skill.examples.length,
  );
}

function Proof({ skill }: { skill: Skill }) {
  const { about } = useLanguage().texts;
  const { explorer } = about;
  const jobs = jobsWith(skill);
  return (
    <div className="proof chosen">
      <Heading level={3}>{about.skills[skill.id]}</Heading>
      {skill.examples.length > 0 && (
        <VStack gap={2}>
          <Text weight="semibold">{explorer.seeIt}</Text>
          <ul className="results arriving">
            {skill.examples.map(({ text, href }) => (
              <li key={text}>
                <Link href={href} color="primary" isExternalLink={href.startsWith("https:")}>
                  {about.examples[text]}
                </Link>
              </li>
            ))}
          </ul>
        </VStack>
      )}
      {jobs.length > 0 && (
        <VStack gap={2}>
          <Text weight="semibold">
            {skill.isInEveryJob ? explorer.inAllJobs : explorer.fromWork}
          </Text>
          <ul className="results arriving">
            {jobs.map(({ company, years, achievements }) => (
              <li key={company}>
                <VStack gap={1}>
                  <Text weight="medium">
                    <bdi>{company}</bdi>, <bdi dir="ltr">{years}</bdi>
                  </Text>
                  {achievements.map((achievement) => (
                    <Text key={achievement} as="p" color="secondary">
                      {about.achievements[achievement]}
                    </Text>
                  ))}
                </VStack>
              </li>
            ))}
          </ul>
        </VStack>
      )}
    </div>
  );
}
