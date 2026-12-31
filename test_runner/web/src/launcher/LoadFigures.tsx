import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";

import { useLanguage } from "../language/Language";
import { measure, type LoadLaunch } from "./loadRun";
import { linePath, timeTop, windows } from "./responseTimes";

interface LoadFiguresProps {
  launch: LoadLaunch;
  /** The visitors that are searching now, or the most there were. */
  visitors: number;
}

/** What a load or stress launch has measured so far. */
export function LoadFigures({ launch, visitors }: LoadFiguresProps) {
  const { texts, format } = useLanguage();
  const { load } = texts.launcher;
  const total = measure(launch.requests, launch.length);
  const figures = [
    { name: load.visitors, value: String(visitors) },
    { name: load.requests, value: format.number(total.requests) },
    { name: load.failed, value: format.number(total.failures) },
    { name: load.percentile, value: total.requests ? format.milliseconds(total.percentile95) : "–" },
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
  const { texts, format } = useLanguage();
  const { load } = texts.launcher;
  const { planned } = launch;
  const parts = windows(launch);
  const top = timeTop(parts);
  const hasParts = parts.length > 0;
  return (
    // Time runs from left to right in every language.
    <figure className="response-chart" dir="ltr">
      <figcaption>
        <Text weight="medium">{load.responseTime}</Text>
        <span className="legend">
          <span data-line="percentile" aria-hidden="true" />
          <Text>{load.mostFaster}</Text>
        </span>
        <span className="legend">
          <span data-line="median" aria-hidden="true" />
          <Text>{load.halfFaster}</Text>
        </span>
      </figcaption>
      <div className="response-scale">
        <Text color="secondary" hasTabularNumbers>
          {hasParts ? format.milliseconds(top) : ""}
        </Text>
        <Text color="secondary">0</Text>
      </div>
      <svg
        viewBox="0 0 100 100"
        preserveAspectRatio="none"
        role="img"
        aria-label={load.chart}
      >
        <path data-line="percentile" d={linePath(parts, (part) => part.percentile95, top, planned)} />
        <path data-line="median" d={linePath(parts, (part) => part.median, top, planned)} />
      </svg>
      <div className="chart-ends response-ends">
        <Text color="secondary">{texts.units.seconds("0")}</Text>
        <Text color="secondary" hasTabularNumbers>
          {format.duration(planned)}
        </Text>
      </div>
    </figure>
  );
}
