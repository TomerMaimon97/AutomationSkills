import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Text } from "@astryxdesign/core/Text";
import { Tooltip } from "@astryxdesign/core/Tooltip";
import { VStack } from "@astryxdesign/core/VStack";
import { Link } from "react-router";

import type { ResultStatus, RunSummary } from "../api/client";
import { counted, words } from "../kinds/kind";
import { BAR_ORDER, moment, resultCount, STATUSES, target } from "../kinds/runs";

const MOST_COLUMNS = 20;
const LEGEND: { status: ResultStatus; label: string }[] = [
  { status: "passed", label: "Passed" },
  { status: "known_defect", label: "Known defect" },
  { status: "skipped", label: "Skipped" },
  { status: "failed", label: "Failed or broken" },
];

function summary(run: RunSummary): string {
  const counts = STATUSES.filter((status) => run.counts[status]).map(
    (status) => `${run.counts[status]} ${words(status).toLowerCase()}`,
  );
  return `${target(run)}, ${moment(run.started_at)}: ${counts.join(", ") || "no results"}`;
}

/** How the latest runs ended, one column each. The newest is on the right. */
export function RunsChart({ runs }: { runs: RunSummary[] }) {
  const shown = runs.slice(0, MOST_COLUMNS).reverse();
  const [oldest, newest] = [shown[0], shown.at(-1)];
  if (!oldest || !newest) return null;
  const most = Math.max(1, ...shown.map(resultCount));
  return (
    <section>
      <VStack gap={3}>
        <VStack gap={1}>
          <Heading level={2}>Results over time</Heading>
          <Text color="secondary">
            Each column is a run, and its height is the number of tests. The tallest had{" "}
            {counted(most, "test")}.
          </Text>
        </VStack>
        <HStack gap={4} wrap="wrap">
          {LEGEND.map(({ status, label }) => (
            <span key={status} className="legend">
              <span data-status={status} />
              <Text color="secondary">{label}</Text>
            </span>
          ))}
        </HStack>
        <VStack gap={1}>
          <ul className="runs-chart">
            {shown.map((run) => (
              <li key={run.id}>
                <Tooltip content={summary(run)}>
                  <Link to={`/runs/${run.id}`} aria-label={summary(run)}>
                    <span
                      className="column"
                      style={{ height: `${(100 * resultCount(run)) / most}%` }}
                    >
                      {BAR_ORDER.map((status) => {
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
            <Text color="secondary">{moment(oldest.started_at)}</Text>
            {newest !== oldest && <Text color="secondary">{moment(newest.started_at)}</Text>}
          </div>
        </VStack>
      </VStack>
    </section>
  );
}
