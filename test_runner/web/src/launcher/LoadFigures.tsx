import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";

import { duration } from "../kinds/runs";
import { measure, type LoadLaunch } from "./loadRun";
import { linePath, milliseconds, timeTop, windows } from "./responseTimes";

interface LoadFiguresProps {
  launch: LoadLaunch;
  /** The visitors that are searching now, or the most there were. */
  visitors: number;
}

/** What a load or stress launch has measured so far. */
export function LoadFigures({ launch, visitors }: LoadFiguresProps) {
  const total = measure(launch.requests, launch.length);
  const figures = [
    { name: "Visitors", value: String(visitors) },
    { name: "Requests", value: total.requests.toLocaleString("en-GB") },
    { name: "Failed", value: total.failures.toLocaleString("en-GB") },
    { name: "95% within", value: total.requests ? milliseconds(total.percentile95) : "–" },
  ];
  return (
    <VStack gap={6}>
      <dl className="figures">
        {figures.map(({ name, value }) => (
          <div key={name}>
            <dt>{name}</dt>
            <dd className="figure">{value}</dd>
          </div>
        ))}
      </dl>
      <ResponseChart launch={launch} />
    </VStack>
  );
}

/** The response times over the whole planned time, so the lines grow from the left. */
function ResponseChart({ launch }: { launch: LoadLaunch }) {
  const { planned } = launch;
  const parts = windows(launch);
  const top = timeTop(parts);
  const hasParts = parts.length > 0;
  return (
    <figure className="response-chart">
      <figcaption>
        <Text weight="medium">Response time</Text>
        <span className="legend">
          <span data-line="percentile" aria-hidden="true" />
          <Text>95% were faster</Text>
        </span>
        <span className="legend">
          <span data-line="median" aria-hidden="true" />
          <Text>Half were faster</Text>
        </span>
      </figcaption>
      <div className="response-scale">
        <Text color="secondary" hasTabularNumbers>
          {hasParts ? milliseconds(top) : ""}
        </Text>
        <Text color="secondary">0</Text>
      </div>
      <svg
        viewBox="0 0 100 100"
        preserveAspectRatio="none"
        role="img"
        aria-label="Response times during the launch"
      >
        <path data-line="percentile" d={linePath(parts, (part) => part.percentile95, top, planned)} />
        <path data-line="median" d={linePath(parts, (part) => part.median, top, planned)} />
      </svg>
      <div className="chart-ends response-ends">
        <Text color="secondary">0 s</Text>
        <Text color="secondary" hasTabularNumbers>
          {duration(planned)}
        </Text>
      </div>
    </figure>
  );
}
