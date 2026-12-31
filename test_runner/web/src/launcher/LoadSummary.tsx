import { Heading } from "@astryxdesign/core/Heading";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { useEffect, useRef } from "react";

import { nameOf } from "../kinds/kind";
import { useLanguage } from "../language/Language";
import { LoadFigures } from "./LoadFigures";
import { loadReport } from "./loadReport";
import { loadVerdict, measuredSteps, type LoadLaunch, type MeasuredStep } from "./loadRun";
import { ReportButtons, type Report } from "./ReportButtons";
import { share } from "./responseTimes";
import { stressReport } from "./stressReport";

/** Less than this cannot be drawn. */
const SHORTEST = 1000;

/** How a load or stress launch ended, with its report to download. */
export function LoadSummary({ launch, onAgain }: { launch: LoadLaunch; onAgain: () => void }) {
  const { kind, settings, length } = launch;
  const language = useLanguage();
  const { launcher } = language.texts;
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => heading.current?.focus(), []);

  const report: Report =
    kind === "load"
      ? { id: "load", make: () => loadReport(launch) }
      : { id: "stress", make: () => stressReport(launch) };
  const hasReport = length >= SHORTEST && launch.requests.length > 0;

  return (
    <VStack gap={6}>
      <VStack gap={1}>
        <Heading level={2} ref={heading} tabIndex={-1}>
          {loadVerdict(launch, language)}
        </Heading>
        <Text color="secondary" hasTabularNumbers>
          {launcher.where(nameOf(settings.site), settings.environment)},{" "}
          {language.format.duration(length)}
        </Text>
      </VStack>
      <ReportButtons reports={hasReport ? [report] : []} settings={settings} onAgain={onAgain} />
      {hasReport && (
        <>
          <LoadFigures launch={launch} visitors={launch.steps.at(-1)?.visitors ?? 0} />
          {kind === "stress" && (
            <VStack gap={2}>
              <Heading level={3}>{launcher.load.everyStep}</Heading>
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
  const { texts, format } = useLanguage();
  const { load } = texts.launcher;
  return (
    <li className="load-step">
      <Text weight="medium" hasTabularNumbers>
        {load.stepVisitors(step.visitors)}
      </Text>
      <Text>{load.states[step.state]}</Text>
      <Text color="secondary" hasTabularNumbers>
        {load.stepFigures(share(step), format.milliseconds(step.percentile95))}
      </Text>
    </li>
  );
}
