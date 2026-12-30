import { Heading } from "@astryxdesign/core/Heading";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";

import type { RunSummary } from "../api/client";
import { useSite } from "../api/site";
import { Bar } from "../components/Bar";
import { Counts } from "../components/Result";
import { RunsChart } from "../components/RunsChart";
import { counted, words } from "../kinds/kind";
import { BAR_ORDER, moment, passTrend, resultCount, runTime, target } from "../kinds/runs";
import { Section } from "./Section";

const MOST_RUNS = 4;
/** Fewer runs show no change over time. */
const FEWEST_COLUMNS = 3;

/** How the newest run ended, and the ones before it. */
export function Runs({ runs }: { runs: RunSummary[] }) {
  const { onSite } = useSite();
  const run = runs[0];
  return (
    <Section
      id="runs"
      title="How the tests ended"
      text="Staging has bugs on purpose, so tests that fail there can be right."
    >
      {run && (
        <>
          <VStack gap={3}>
            <Text type="large" weight="medium">
              {passTrend(run, runs)}
            </Text>
            <div className="split">
              <ResultsBar run={run} />
            </div>
            <Counts run={run} />
            <Text color="secondary">
              {target(run)}, {moment(run.started_at)}, in {runTime(run)}
            </Text>
          </VStack>
          {runs.length >= FEWEST_COLUMNS && <RunsChart runs={runs} />}
        </>
      )}
      <VStack gap={2}>
        <Heading level={3}>Latest runs</Heading>
        <ul className="results">
          {runs.slice(0, MOST_RUNS).map((one) => (
            <li key={one.id} className="run">
              <VStack gap={0}>
                <Link color="primary" weight="medium" href={`/runs/${one.id}`}>
                  {moment(one.started_at)}
                </Link>
                <Text color="secondary">{target(one)}</Text>
              </VStack>
              <VStack gap={2}>
                <ResultsBar run={one} />
                <Text color="secondary" hasTabularNumbers>
                  {one.counts.passed ?? 0} of {counted(resultCount(one), "test")} passed
                </Text>
              </VStack>
            </li>
          ))}
          {!run && (
            <li>
              <Text color="secondary">
                No runs yet. They appear here once the results of a test run are uploaded.
              </Text>
            </li>
          )}
        </ul>
        {run && <Link href={onSite("/runs")}>All test runs</Link>}
      </VStack>
    </Section>
  );
}

function ResultsBar({ run }: { run: RunSummary }) {
  return (
    <Bar>
      {BAR_ORDER.map((status) => {
        const count = run.counts[status];
        return count ? (
          <span
            key={status}
            data-status={status}
            title={`${count} ${words(status).toLowerCase()}`}
            style={{ flexGrow: count }}
          />
        ) : null;
      })}
    </Bar>
  );
}
