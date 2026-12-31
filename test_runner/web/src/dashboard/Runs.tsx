import { Heading } from "@astryxdesign/core/Heading";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";

import type { RunSummary } from "../api/client";
import { useSite } from "../api/site";
import { Bar } from "../components/Bar";
import { Counts } from "../components/Result";
import { RunsChart } from "../components/RunsChart";
import { BAR_ORDER, passTrend, resultCount, runTime, target } from "../kinds/runs";
import { useLanguage } from "../language/Language";
import { Section } from "./Section";

const MOST_RUNS = 4;
/** Fewer runs show no change over time. */
const FEWEST_COLUMNS = 3;

/** How the newest run ended, and the ones before it. */
export function Runs({ runs }: { runs: RunSummary[] }) {
  const { onSite } = useSite();
  const language = useLanguage();
  const { texts, format } = language;
  const run = runs[0];
  return (
    <Section
      id="runs"
      title={texts.dashboard.runs.title}
      text={texts.dashboard.runs.text}
    >
      {run && (
        <>
          <VStack gap={3}>
            <Text type="large" weight="medium">
              {passTrend(run, runs, language)}
            </Text>
            <div className="split">
              <ResultsBar run={run} />
            </div>
            <Counts run={run} />
            <Text color="secondary">
              {texts.dashboard.runs.details(
                target(run, language),
                format.moment(run.started_at),
                runTime(run, language),
              )}
            </Text>
          </VStack>
          {runs.length >= FEWEST_COLUMNS && <RunsChart runs={runs} />}
        </>
      )}
      <VStack gap={2}>
        <Heading level={3}>{texts.dashboard.runs.latest}</Heading>
        <ul className="results">
          {runs.slice(0, MOST_RUNS).map((one) => (
            <li key={one.id} className="run">
              <VStack gap={0}>
                <Link color="primary" weight="medium" href={`/runs/${one.id}`}>
                  {format.moment(one.started_at)}
                </Link>
                <Text color="secondary">{target(one, language)}</Text>
              </VStack>
              <VStack gap={2}>
                <ResultsBar run={one} />
                <Text color="secondary" hasTabularNumbers>
                  {texts.runs.passedOf(one.counts.passed ?? 0, resultCount(one))}
                </Text>
              </VStack>
            </li>
          ))}
          {!run && (
            <li>
              <Text color="secondary">{texts.dashboard.runs.noneYet}</Text>
            </li>
          )}
        </ul>
        {run && <Link href={onSite("/runs")}>{texts.runs.all}</Link>}
      </VStack>
    </Section>
  );
}

function ResultsBar({ run }: { run: RunSummary }) {
  const { ended } = useLanguage().texts.runs;
  return (
    <Bar>
      {BAR_ORDER.map((status) => {
        const count = run.counts[status];
        return count ? (
          <span
            key={status}
            data-status={status}
            title={ended[status](count)}
            style={{ flexGrow: count }}
          />
        ) : null;
      })}
    </Bar>
  );
}
