import { Heading } from "@astryxdesign/core/Heading";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";

import { useLanguage } from "../language/Language";
import { JOBS } from "./profile";
import { jobsWith, type Skill } from "./skills";

/** The jobs, newest first. Those that needed the chosen skill are marked. */
export function Experience({ skill }: { skill: Skill }) {
  const { about } = useLanguage().texts;
  const using = jobsWith(skill).map(({ company }) => company);
  return (
    <section id="experience" className="story-section" tabIndex={-1}>
      <VStack gap={4}>
        <Heading level={2}>{about.sections.experience}</Heading>
        <ol className="results jobs">
          {JOBS.map(({ id, company, logo, years, achievements }) => {
            const { field, size, role, results } = about.jobs[id];
            const isUsed = using.includes(company);
            return (
              <li key={company} className="job" data-used={isUsed || undefined}>
                <VStack gap={1}>
                  <div className="job-company">
                    <img src={logo} alt="" width={48} height={48} />
                    <VStack gap={0}>
                      <Heading level={3}>{company}</Heading>
                      <Text>{role}</Text>
                    </VStack>
                  </div>
                  <Text color="secondary" hasTabularNumbers>
                    <bdi dir="ltr">{years}</bdi>
                  </Text>
                  <Text color="secondary">
                    <bdi>{field}</bdi>, <bdi>{size}</bdi>
                  </Text>
                  {isUsed && (
                    <span>
                      <Token size="sm" color="orange" label={about.explorer.used(about.skills[skill.id])} />
                    </span>
                  )}
                </VStack>
                <VStack gap={4}>
                  <dl className="job-results">
                    {Object.values(results).map(({ name, value }) => (
                      <div key={name}>
                        <dt>{name}</dt>
                        <dd>{value}</dd>
                      </div>
                    ))}
                  </dl>
                  <ul className="achievements">
                    {achievements.map((achievement) => (
                      <li
                        key={achievement}
                        data-used={skill.usedFor.includes(achievement) || undefined}
                      >
                        {about.achievements[achievement]}
                      </li>
                    ))}
                  </ul>
                </VStack>
              </li>
            );
          })}
        </ol>
      </VStack>
    </section>
  );
}
