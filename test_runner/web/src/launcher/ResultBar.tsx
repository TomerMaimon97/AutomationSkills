import type { ResultStatus } from "../api/client";
import { words } from "../kinds/kind";
import { BAR_ORDER } from "../kinds/runs";
import { count, type Slot } from "./schedule";

/** The finished tests in the colours of their results. The rest of the bar stays empty. */
export function ResultBar({ slots, total }: { slots: Slot[]; total: number }) {
  const counts = count(slots);
  return (
    <div
      className="bar launch-progress"
      role="progressbar"
      aria-label="Finished tests"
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

const SHOWN: { name: string; statuses: ResultStatus[] }[] = [
  { name: "Passed", statuses: ["passed"] },
  { name: "Failed", statuses: ["failed", "broken"] },
  { name: words("known_defect"), statuses: ["known_defect"] },
  { name: "Skipped", statuses: ["skipped"] },
];

/** The number of tests of each result, in large figures. */
export function Tallies({ slots }: { slots: Slot[] }) {
  const counts = count(slots);
  return (
    <dl className="figures tallies">
      {SHOWN.map(({ name, statuses }) => (
        <div key={name} className="legend">
          <span data-status={statuses[0]} aria-hidden="true" />
          <dt>{name}</dt>
          <dd className="figure">
            {statuses.reduce((sum, status) => sum + (counts[status] ?? 0), 0)}
          </dd>
        </div>
      ))}
    </dl>
  );
}
