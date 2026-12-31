import type { ResultStatus } from "../api/client";
import { BAR_ORDER } from "../kinds/runs";
import { useLanguage } from "../language/Language";
import { count, type Slot } from "./schedule";

/** The finished tests in the colours of their results. The rest of the bar stays empty. */
export function ResultBar({ slots, total }: { slots: Slot[]; total: number }) {
  const { live } = useLanguage().texts.launcher;
  const counts = count(slots);
  return (
    <div
      className="bar launch-progress"
      role="progressbar"
      aria-label={live.finishedTests}
      aria-valuemin={0}
      aria-valuemax={total}
      aria-valuenow={slots.length}
    >
      {BAR_ORDER.map((status) => (
        <span key={status} data-status={status} style={{ flexGrow: counts[status] ?? 0 }} />
      ))}
      <span style={{ flexGrow: total - slots.length }} />
    </div>
  );
}

const SHOWN: [ResultStatus, ...ResultStatus[]][] = [
  ["passed"],
  ["failed", "broken"],
  ["known_defect"],
  ["skipped"],
];

/** The number of tests of each result, in large figures. */
export function Tallies({ slots }: { slots: Slot[] }) {
  const { values } = useLanguage().texts;
  const counts = count(slots);
  return (
    <dl className="figures tallies">
      {SHOWN.map((statuses) => (
        <div key={statuses[0]} className="legend">
          <span data-status={statuses[0]} aria-hidden="true" />
          <dt>{values[statuses[0]]}</dt>
          <dd className="figure">
            {statuses.reduce((sum, status) => sum + (counts[status] ?? 0), 0)}
          </dd>
        </div>
      ))}
    </dl>
  );
}
