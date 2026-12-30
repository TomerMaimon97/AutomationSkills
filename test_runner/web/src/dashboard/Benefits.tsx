import { Slider } from "@astryxdesign/core/Slider";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import { useState } from "react";

import { counted } from "../kinds/kind";
import { BreakEvenChart } from "./BreakEvenChart";
import { Estimate, hours, MONTHS, UPKEEP_MINUTES, USUAL, type Assumptions } from "./estimate";
import { Section } from "./Section";

const SLIDERS: {
  name: keyof Assumptions;
  label: string;
  min: number;
  max: number;
  step: number;
  format: (value: number) => string;
}[] = [
  {
    name: "minutes",
    label: "Checking one case by hand",
    min: 1,
    max: 15,
    step: 1,
    format: (value) => counted(value, "minute"),
  },
  {
    name: "runs",
    label: "Runs of all cases",
    min: 1,
    max: 10,
    step: 1,
    format: (value) => `${value} a week`,
  },
  {
    name: "writing",
    label: "Writing one automated test",
    min: 10,
    max: 120,
    step: 10,
    format: (value) => counted(value, "minute"),
  },
];

function result(estimate: Estimate): string {
  const { breakEven, savedMonthly } = estimate;
  if (breakEven === null) return "With these values, the tests do not pay for themselves within a year.";
  const time =
    breakEven < 1 ? "in less than a month" : `in about ${counted(Math.round(breakEven), "month")}`;
  return `The tests pay for themselves ${time}, then save ${hours(savedMonthly)} a month.`;
}

/** What the automated tests are worth: the hours they cost against the hours by hand. */
export function Benefits({ automated }: { automated: number }) {
  const [assumptions, setAssumptions] = useState(USUAL);
  const estimate = new Estimate(automated, assumptions);
  const saved = estimate.saved(MONTHS);
  return (
    <Section
      id="benefits"
      title="What the tests save"
      text="Checking by hand costs the same every time. A test costs time once, and then repeats the check by itself."
    >
      {automated === 0 ? (
        <Text color="secondary">This site has no automated tests yet, so they save nothing.</Text>
      ) : (
        <>
          <VStack gap={2}>
            <span>
              <Token size="sm" label="Estimate" />
            </span>
            <p className="benefit" role="status">
              {result(estimate)}
            </p>
            {saved > 0 && <Text color="secondary">{hours(saved)} saved in the first year.</Text>}
          </VStack>
          <div className="benefits">
            <BreakEvenChart estimate={estimate} />
            <VStack gap={5}>
              {SLIDERS.map(({ name, label, min, max, step, format }) => (
                <Slider
                  key={name}
                  label={label}
                  min={min}
                  max={max}
                  step={step}
                  value={assumptions[name]}
                  onChange={(value: number) => setAssumptions((before) => ({ ...before, [name]: value }))}
                  formatValue={format}
                  valueDisplay="text"
                />
              ))}
              <Text as="p" color="secondary">
                Counts the {counted(automated, "automated case")} here, and {UPKEEP_MINUTES} minutes
                a month to keep each test working. These times are assumptions, not measurements, so
                try your own.
              </Text>
            </VStack>
          </div>
        </>
      )}
    </Section>
  );
}
