import { HStack } from "@astryxdesign/core/HStack";
import { Token } from "@astryxdesign/core/Token";

import type { ResultStatus, RunSummary } from "../api/client";
import { words } from "../kinds/kind";
import { STATUSES } from "../kinds/runs";

const COLORS: Partial<Record<ResultStatus, "green" | "orange" | "red">> = {
  failed: "red",
  broken: "red",
  known_defect: "orange",
  passed: "green",
};

export function Result({ status, count }: { status: ResultStatus; count?: number }) {
  const text = words(status);
  return (
    <Token
      size="sm"
      color={COLORS[status] ?? "default"}
      label={count === undefined ? text : `${count} ${text.toLowerCase()}`}
    />
  );
}

export function Counts({ run }: { run: RunSummary }) {
  return (
    <HStack gap={1} wrap="wrap">
      {STATUSES.map((status) => {
        const count = run.counts[status];
        return count ? <Result key={status} status={status} count={count} /> : null;
      })}
    </HStack>
  );
}
