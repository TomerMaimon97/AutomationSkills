import { Heading } from "@astryxdesign/core/Heading";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { useEffect, useRef } from "react";

import { label } from "../components/Value";
import { SITES } from "../kinds/kind";
import { duration } from "../kinds/runs";
import { LoadFigures } from "./LoadFigures";
import { loadReport } from "./loadReport";
import { loadVerdict, measuredSteps, type LoadLaunch, type MeasuredStep } from "./loadRun";
import { ReportButtons, type Report } from "./ReportButtons";
import { milliseconds, share } from "./responseTimes";
import { STATES, stressReport } from "./stressReport";

/** Less than this cannot be drawn. */
const SHORTEST = 1000;

/** How a load or stress launch ended, with its report to download. */
export function LoadSummary({ launch, onAgain }: { launch: LoadLaunch; onAgain: () => void }) {
  const { kind, settings, length } = launch;
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => heading.current?.focus(), []);

  const report: Report =
    kind === "load"
      ? { name: "Load report", make: () => loadReport(launch) }
      : { name: "Stress report", make: () => stressReport(launch) };
  const hasReport = length >= SHORTEST && launch.requests.length > 0;

  return (
    <VStack gap={6}>
      <VStack gap={1}>
        <Heading level={2} ref={heading} tabIndex={-1}>
          {loadVerdict(launch)}
        </Heading>
        <Text color="secondary" hasTabularNumbers>
          {label(settings.site, SITES)} on {settings.environment}, {duration(length)}
        </Text>
      </VStack>
      <ReportButtons reports={hasReport ? [report] : []} settings={settings} onAgain={onAgain} />
      {hasReport && (
        <>
          <LoadFigures launch={launch} visitors={launch.steps.at(-1)?.visitors ?? 0} />
          {kind === "stress" && (
            <VStack gap={2}>
              <Heading level={3}>Every step</Heading>
              <ul className="results">
                {measuredSteps(launch).map((step) => (
                  <Step key={step.visitors} step={step} />
                ))}
              </ul>
            </VStack>
          )}
        </>
      )}
    </VStack>
  );
}

function Step({ step }: { step: MeasuredStep }) {
  return (
    <li className="load-step">
      <Text weight="medium" hasTabularNumbers>
        {step.visitors} visitors
      </Text>
      <Text>{STATES[step.state]}</Text>
      <Text color="secondary" hasTabularNumbers>
        {share(step)} failed, 95% within {milliseconds(step.percentile95)}
      </Text>
    </li>
  );
}
