import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Text } from "@astryxdesign/core/Text";
import { Tooltip } from "@astryxdesign/core/Tooltip";
import { VStack } from "@astryxdesign/core/VStack";
import { useState, type CSSProperties } from "react";
import { Link } from "react-router";

import type { ResultStatus, RunSummary } from "../api/client";
import { BAR_ORDER, resultCount, STATUSES, target } from "../kinds/runs";
import { useLanguage } from "../language/Language";
import type { Language } from "../language/languages";

const MOST_COLUMNS = 20;
const LEGEND: { status: ResultStatus; with?: ResultStatus }[] = [
  { status: "passed" },
  { status: "known_defect" },
  { status: "skipped" },
  { status: "failed", with: "broken" },
];

function summary(run: RunSummary, language: Language): string {
  const { ended, chart } = language.texts.runs;
  const counts = STATUSES.filter((status) => run.counts[status]).map(
    (status) => ended[status](run.counts[status] ?? 0),
  );
  return `${target(run, language)}, ${language.format.moment(run.started_at)}: ${counts.join(", ") || chart.noResults}`;
}

/** How the latest runs ended, one column each. The newest is on the right. */
export function RunsChart({ runs }: { runs: RunSummary[] }) {
  const language = useLanguage();
  const { texts, format } = language;
  const { chart } = texts.runs;
  const [hidden, setHidden] = useState<ResultStatus[]>([]);
  const shown = runs.slice(0, MOST_COLUMNS).reverse();
  const [oldest, newest] = [shown[0], shown.at(-1)];
  if (!oldest || !newest) return null;
  const visible = BAR_ORDER.filter((status) => !hidden.includes(status));
  const height = (run: RunSummary) =>
    visible.reduce((sum, status) => sum + (run.counts[status] ?? 0), 0);
  const most = Math.max(1, ...shown.map(height));
  const toggle = (statuses: ResultStatus[]) =>
    setHidden((before) =>
      statuses.some((status) => before.includes(status))
        ? before.filter((status) => !statuses.includes(status))
        : [...before, ...statuses],
    );
  return (
    <section>
      <VStack gap={3}>
        <VStack gap={1}>
          <Heading level={3}>{chart.title}</Heading>
          <Text color="secondary">{chart.intro(Math.max(...shown.map(resultCount)))}</Text>
        </VStack>
        <HStack gap={4} wrap="wrap">
          {LEGEND.map(({ status, with: other }) => (
            <button
              key={status}
              type="button"
              className="legend"
              aria-pressed={!hidden.includes(status)}
              onClick={() => toggle(other ? [status, other] : [status])}
            >
              <span data-status={status} />
              <Text color="secondary">{other ? chart.failedOrBroken : texts.values[status]}</Text>
            </button>
          ))}
        </HStack>
        {/* Time runs from left to right in every language. */}
        <VStack gap={1} dir="ltr">
          <ul className="runs-chart">
            {shown.map((run, index) => (
              <li key={run.id} style={{ "--row": index } as CSSProperties}>
                <Tooltip content={summary(run, language)}>
                  <Link to={`/runs/${run.id}`} aria-label={summary(run, language)}>
                    <span
                      className="column"
                      style={{ height: `${(100 * height(run)) / most}%` }}
                    >
                      {visible.map((status) => {
                        const count = run.counts[status];
                        return count ? (
                          <span key={status} data-status={status} style={{ flexGrow: count }} />
                        ) : null;
                      })}
                    </span>
                  </Link>
                </Tooltip>
              </li>
            ))}
          </ul>
          <div className="chart-ends">
            <Text color="secondary">{format.moment(oldest.started_at)}</Text>
            {newest !== oldest && <Text color="secondary">{format.moment(newest.started_at)}</Text>}
          </div>
        </VStack>
      </VStack>
    </section>
  );
}
