import { Heading } from "@astryxdesign/core/Heading";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VisuallyHidden } from "@astryxdesign/core/VisuallyHidden";
import { VStack } from "@astryxdesign/core/VStack";

import { useRef } from "react";

import { counted } from "../kinds/kind";
import { JOBS, textOf } from "./profile";
import { OTHER_SKILLS, SKILL_GROUPS, type Skill } from "./skills";

/** Pixels of the proof on the screen that are enough to notice it. */
const LEAST_SEEN = 160;

/** Every skill as a button, beside the jobs and the examples of the chosen one. */
export function SkillExplorer(props: { chosen: Skill; onChoose: (skill: Skill) => void }) {
  const { chosen, onChoose } = props;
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
    <section>
      <VStack gap={4}>
        <VStack gap={1}>
          <Heading level={2}>Skills, and where to see them</Heading>
          <Text as="p" color="secondary" className="intro">
            Choose a skill to see where Tomer used it, and how it works in this project.
          </Text>
        </VStack>
        <div className="skills">
          <VStack gap={5}>
            {SKILL_GROUPS.map(({ name, skills }) => (
              <div key={name} className="skill-group" role="group" aria-label={name}>
                <Text color="secondary">{name}</Text>
                <div className="skill-choices">
                  {skills.map((skill) => (
                    <button
                      key={skill.id}
                      type="button"
                      className="skill"
                      aria-pressed={skill === chosen}
                      onClick={() => choose(skill)}
                    >
                      {skill.name}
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
          <Text color="secondary">Also works with</Text>
          <Text>{OTHER_SKILLS}</Text>
        </div>
        <div role="status">
          <VisuallyHidden>{summary(chosen)}</VisuallyHidden>
        </div>
      </VStack>
    </section>
  );
}

function jobsWith({ usedFor }: Skill) {
  return JOBS.map((job) => ({
    ...job,
    achievements: job.achievements.filter((achievement) => usedFor.includes(achievement)),
  })).filter(({ achievements }) => achievements.length > 0);
}

/** For screen readers, because the proof changes away from the chosen button. */
function summary(skill: Skill): string {
  const jobs = jobsWith(skill).map(({ company }) => company);
  const used = jobs.length > 0 ? `used at ${jobs.join(" and ")}` : "used in this project";
  const number = skill.examples.length;
  return `${skill.name}: ${used}${number > 0 ? `, with ${counted(number, "example")} here` : ""}.`;
}

function Proof({ skill }: { skill: Skill }) {
  const jobs = jobsWith(skill);
  return (
    <div className="proof">
      <Heading level={3}>{skill.name}</Heading>
      {skill.examples.length > 0 && (
        <VStack gap={2}>
          <Text weight="semibold">See it in this project</Text>
          <ul className="results arriving">
            {skill.examples.map(({ text, href }) => (
              <li key={text}>
                <Link href={href} color="primary" isExternalLink={href.startsWith("https:")}>
                  {text}
                </Link>
              </li>
            ))}
          </ul>
        </VStack>
      )}
      {jobs.length > 0 && (
        <VStack gap={2}>
          <Text weight="semibold">Used at work</Text>
          <ul className="results arriving">
            {jobs.map(({ company, years, achievements }) => (
              <li key={company}>
                <VStack gap={1}>
                  <Text weight="medium">
                    {company}, {years}
                  </Text>
                  {achievements.map((achievement) => (
                    <Text key={achievement} as="p" color="secondary">
                      {textOf(achievement)}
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
