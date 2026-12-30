import { Button } from "@astryxdesign/core/Button";
import { Collapsible } from "@astryxdesign/core/Collapsible";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Link } from "@astryxdesign/core/Link";
import { MetadataList, MetadataListItem } from "@astryxdesign/core/MetadataList";
import { SegmentedControl, SegmentedControlItem } from "@astryxdesign/core/SegmentedControl";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { useState } from "react";
import { useParams } from "react-router";

import type { ResultStatus, Run, RunResult } from "../api/client";
import { useSite } from "../api/site";
import { useLoaded } from "../api/useLoaded";
import { useAsk } from "../components/Assistant";
import { Problem } from "../components/Problem";
import { Counts, Result } from "../components/Result";
import { words } from "../kinds/kind";
import { duration, moment, resultCount, runTime, STATUSES, target, testTitle, version } from "../kinds/runs";

/** One run. The server sends its failures first. */
export function RunPage() {
  const { id = "" } = useParams();
  const { data: run, error, reload } = useLoaded<Run>(`/api/runs/${encodeURIComponent(id)}`);
  const { onSite } = useSite();
  const [shown, setShown] = useState<ResultStatus | "all">("all");
  const back = <Link href={onSite("/runs")}>All test runs</Link>;
  if (error) {
    return (
      <VStack gap={4} hAlign="start">
        {back}
        <Problem
          title="This run could not be loaded"
          error={error}
          action={{ label: "Try again", onClick: reload }}
        />
      </VStack>
    );
  }
  if (!run) return <Skeleton height={320} />;
  const statuses = STATUSES.filter((status) => run.counts[status]);
  return (
    <VStack gap={6}>
      <VStack gap={2} hAlign="start">
        {back}
        <Heading level={1}>{target(run)}</Heading>
        <Counts run={run} />
      </VStack>
      <MetadataList columns="multi">
        <MetadataListItem label="Started">{moment(run.started_at)}</MetadataListItem>
        <MetadataListItem label="Time">{runTime(run)}</MetadataListItem>
        <MetadataListItem label="Version">
          <Text type={run.commit ? "code" : "body"}>{version(run.commit)}</Text>
        </MetadataListItem>
      </MetadataList>
      <VStack gap={2}>
        <Heading level={2}>Results</Heading>
        {statuses.length > 1 && (
          <div className="choice">
            <SegmentedControl
              label="Show results"
              value={shown}
              onChange={(value) => setShown(value as ResultStatus | "all")}
            >
              <SegmentedControlItem value="all" label={`All ${resultCount(run)}`} />
              {statuses.map((status) => (
                <SegmentedControlItem
                  key={status}
                  value={status}
                  label={`${words(status)} ${run.counts[status]}`}
                />
              ))}
            </SegmentedControl>
          </div>
        )}
        {/* The key lets the results arrive again for another choice. */}
        <ul key={shown} className="results arriving">
          {run.results.map((result, index) =>
            shown === "all" || result.status === shown ? (
              <li key={`${result.test} ${result.parameters}`}>
                <TestResult result={result} runId={run.id} number={index + 1} />
              </li>
            ) : null,
          )}
        </ul>
      </VStack>
    </VStack>
  );
}

function TestResult(props: { result: RunResult; runId: number; number: number }) {
  const { result, runId, number } = props;
  const ask = useAsk();
  const title = testTitle(result.test);
  const { status, case_id, bug_id, message, parameters } = result;
  const steps = result.steps ?? [];
  return (
    <VStack gap={2}>
      <HStack gap={3} wrap="wrap" vAlign="center">
        <Result status={status} />
        <Text as="h3" weight="medium">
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
          {duration(result.duration_ms)}
        </Text>
        {parameters && (
          <Text type="code" color="secondary">
            {parameters}
          </Text>
        )}
        {ask && status !== "passed" && status !== "skipped" && (
          <Button
            size="sm"
            variant="ghost"
            label={`Ask AI about ${title}`}
            onClick={() => ask({ runId, result: number, title })}
          >
            Ask AI
          </Button>
        )}
      </HStack>
      {message && <pre className="error">{message}</pre>}
      {status !== "passed" && steps.length > 0 && (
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
