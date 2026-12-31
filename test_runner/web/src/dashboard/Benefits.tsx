import { Slider } from "@astryxdesign/core/Slider";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import { useState } from "react";

import { useLanguage } from "../language/Language";
import type { Language } from "../language/languages";
import { BreakEvenChart } from "./BreakEvenChart";
import { Estimate, MONTHS, UPKEEP_MINUTES, USUAL } from "./estimate";
import { Section } from "./Section";

const SLIDERS = [
  { name: "minutes", label: "byHand", min: 1, max: 15, step: 1 },
  { name: "runs", label: "runs", min: 1, max: 10, step: 1 },
  { name: "writing", label: "writing", min: 10, max: 120, step: 10 },
] as const;

function result({ breakEven, savedMonthly }: Estimate, { texts, format }: Language): string {
  const { benefits } = texts.dashboard;
  return breakEven === null
    ? benefits.neverPaid
    : benefits.paid(breakEven, format.hours(savedMonthly));
}

/** What the automated tests are worth: the hours they cost against the hours by hand. */
export function Benefits({ automated }: { automated: number }) {
  const language = useLanguage();
  const { texts, format } = language;
  const { benefits } = texts.dashboard;
  const [assumptions, setAssumptions] = useState(USUAL);
  const estimate = new Estimate(automated, assumptions);
  const saved = estimate.saved(MONTHS);
  return (
    <Section
      id="benefits"
      title={benefits.title}
      text={benefits.text}
    >
      {automated === 0 ? (
        <Text color="secondary">{benefits.noTests}</Text>
      ) : (
        <>
          <VStack gap={2}>
            <span>
              <Token size="sm" label={benefits.estimate} />
            </span>
            <p className="benefit" role="status">
              {result(estimate, language)}
            </p>
            {saved > 0 && <Text color="secondary">{benefits.firstYear(format.hours(saved))}</Text>}
          </VStack>
          <div className="benefits">
            <BreakEvenChart estimate={estimate} />
            <VStack gap={5}>
              {SLIDERS.map(({ name, label, min, max, step }) => (
                <Slider
                  key={name}
                  label={benefits[label]}
                  min={min}
                  max={max}
                  step={step}
                  value={assumptions[name]}
                  onChange={(value: number) => setAssumptions((before) => ({ ...before, [name]: value }))}
                  formatValue={(value) =>
                    name === "runs" ? benefits.perWeek(value) : texts.counts.minutes(value)
                  }
                  valueDisplay="text"
                />
              ))}
              <Text as="p" color="secondary">
                {benefits.note(automated, UPKEEP_MINUTES)}
              </Text>
            </VStack>
          </div>
        </>
      )}
    </Section>
  );
}
