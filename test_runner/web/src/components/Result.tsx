import { HStack } from "@astryxdesign/core/HStack";
import { Icon, type IconType } from "@astryxdesign/core/Icon";
import { Token } from "@astryxdesign/core/Token";
import { Bug, CircleCheck, CircleMinus, CircleX, TriangleAlert } from "lucide-react";

import type { ResultStatus, RunSummary } from "../api/client";
import { STATUSES } from "../kinds/runs";
import { useLanguage } from "../language/Language";

const COLORS: Partial<Record<ResultStatus, "green" | "orange" | "red">> = {
  failed: "red",
  broken: "red",
  known_defect: "orange",
  passed: "green",
};

const ICONS: Record<ResultStatus, IconType> = {
  failed: CircleX,
  broken: TriangleAlert,
  known_defect: Bug,
  skipped: CircleMinus,
  passed: CircleCheck,
};

export function Result({ status, count }: { status: ResultStatus; count?: number }) {
  const { texts } = useLanguage();
  return (
    <Token
      size="sm"
      icon={<Icon icon={ICONS[status]} size="xsm" color="inherit" />}
      color={COLORS[status] ?? "default"}
      label={count === undefined ? texts.values[status] : texts.runs.ended[status](count)}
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
