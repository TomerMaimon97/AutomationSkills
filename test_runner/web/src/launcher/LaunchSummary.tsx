import { Button } from "@astryxdesign/core/Button";
import { Collapsible } from "@astryxdesign/core/Collapsible";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { Download, RotateCcw } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { Problem } from "../components/Problem";
import { Result } from "../components/Result";
import { label } from "../components/Value";
import { SITES, words } from "../kinds/kind";
import { duration } from "../kinds/runs";
import { allureReport } from "./allureReport";
import { save } from "./download";
import { verdict, type FinishedLaunch } from "./finished";
import type { LaunchResult } from "./launch";
import { ResultBar, Tallies } from "./ResultBar";
import { testReport } from "./testReport";

/** How a launch ended, with its reports to download. */
export function LaunchSummary(props: { launch: FinishedLaunch; onAgain: () => void }) {
  const { launch, onAgain } = props;
  const { slots, settings } = launch;
  const heading = useRef<HTMLHeadingElement>(null);
  const [error, setError] = useState<Error>();
  useEffect(() => heading.current?.focus(), []);

  const file = `${settings.site}-${settings.environment}`;
  const download = (name: string, make: () => string | Promise<string>) => async () => {
    setError(undefined);
    try {
      save(`${name}-${file}.html`, await make());
    } catch (problem) {
      setError(problem as Error);
    }
  };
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
      <HStack gap={2} wrap="wrap">
        {slots.length > 0 && (
          <>
            <Button
              label="Allure report"
              variant="primary"
              icon={<Icon icon={Download} size="sm" color="inherit" />}
              clickAction={download("allure-report", () => allureReport(launch))}
            />
            <Button
              label="Test report"
              icon={<Icon icon={Download} size="sm" color="inherit" />}
              clickAction={download("test-report", () => testReport(launch))}
            />
          </>
        )}
        <Button
          label="Launch again"
          variant="ghost"
          icon={<Icon icon={RotateCcw} size="sm" color="inherit" />}
          onClick={onAgain}
        />
      </HStack>
      {error && <Problem title="The report could not be made" error={error} />}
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
