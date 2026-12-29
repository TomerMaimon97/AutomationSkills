import { Collapsible } from "@astryxdesign/core/Collapsible";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { useEffect, useRef } from "react";

import { Result } from "../components/Result";
import { label } from "../components/Value";
import { SITES, words } from "../kinds/kind";
import { duration } from "../kinds/runs";
import { accessibilityReport } from "./accessibilityReport";
import { allureReport } from "./allureReport";
import { hasScans } from "./findings";
import { verdict, type FinishedLaunch } from "./finished";
import type { LaunchResult } from "./launch";
import { ReportButtons, type Report } from "./ReportButtons";
import { ResultBar, Tallies } from "./ResultBar";
import { testReport } from "./testReport";

/** How a launch ended, with its reports to download. */
export function LaunchSummary(props: { launch: FinishedLaunch; onAgain: () => void }) {
  const { launch, onAgain } = props;
  const { slots, settings } = launch;
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => heading.current?.focus(), []);

  const reports: Report[] = [
    { name: "Allure report", make: () => allureReport(launch) },
    { name: "Test report", make: () => testReport(launch) },
    ...(hasScans(launch)
      ? [{ name: "Accessibility report", make: () => accessibilityReport(launch) }]
      : []),
  ];
  const attention = slots
    .map(({ result }) => result)
    .filter(({ status }) => ["failed", "broken", "known_defect"].includes(status))
    .sort((one, other) => Number(one.status === "known_defect") - Number(other.status === "known_defect"));

  return (
    <VStack gap={6}>
      <VStack gap={1}>
        <Heading level={2} ref={heading} tabIndex={-1}>
          {verdict(launch)}
        </Heading>
        <Text color="secondary" hasTabularNumbers>
          {label(settings.site, SITES)} on {settings.environment}, {words(settings.browser)},{" "}
          {duration(launch.length)}
        </Text>
      </VStack>
      <VStack gap={3}>
        <ResultBar slots={slots} total={launch.schedule.slots.length} />
        <Tallies slots={slots} />
      </VStack>
      <ReportButtons
        reports={slots.length > 0 ? reports : []}
        settings={settings}
        onAgain={onAgain}
      />
      {attention.length > 0 && (
        <VStack gap={2}>
          <Heading level={3}>Failures and known defects</Heading>
          <ul className="results">
            {attention.map((result) => (
              <li key={`${result.test} ${result.parameters}`}>
                <Failure result={result} />
              </li>
            ))}
          </ul>
        </VStack>
      )}
    </VStack>
  );
}

function Failure({ result }: { result: LaunchResult }) {
  const { status, title, case_id, bug_id, duration_ms, message, tries } = result;
  const steps = result.steps ?? [];
  return (
    <VStack gap={2}>
      <HStack gap={3} wrap="wrap" vAlign="center">
        <Result status={status} />
        <Text as="span" weight="medium">
          {title}
        </Text>
        {case_id && (
          <Link type="code" href={`/cases/${case_id}`}>
            {case_id}
          </Link>
        )}
        {bug_id && (
          <Link type="code" href={`/bugs/${bug_id}`}>
            {bug_id}
          </Link>
        )}
        <Text color="secondary" hasTabularNumbers>
          {duration(duration_ms)}
          {tries > 1 && `, tried ${tries} times`}
        </Text>
      </HStack>
      {message && <pre className="error">{message}</pre>}
      {steps.length > 0 && (
        <Collapsible defaultIsOpen={false} chevronPosition="start" trigger={<Text>Steps</Text>}>
          <ol className="steps">
            {steps.map((step, index) => (
              <li key={index}>
                {step.name}
                {step.status !== "passed" && `: ${words(step.status).toLowerCase()}`}
              </li>
            ))}
          </ol>
        </Collapsible>
      )}
    </VStack>
  );
}
