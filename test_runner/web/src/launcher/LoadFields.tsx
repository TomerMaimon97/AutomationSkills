import { NumberInput } from "@astryxdesign/core/NumberInput";

import { LOAD_LIMITS, STEPS, type LoadKind, type LoadPlan } from "./loadRun";

interface LoadFieldsProps {
  kind: LoadKind;
  plan: LoadPlan;
  onChange: (plan: LoadPlan) => void;
}

/** How many visitors a load or stress launch sends, and for how long. */
export function LoadFields({ kind, plan, onChange }: LoadFieldsProps) {
  const { visitors, seconds } = LOAD_LIMITS[kind];
  const isStress = kind === "stress";
  return (
    <>
      <NumberInput
        label={isStress ? "Most visitors" : "Visitors"}
        description={
          isStress
            ? `Reached in ${STEPS} equal steps, from ${visitors.min} to ${visitors.max}`
            : `At the same time, at most ${visitors.max}`
        }
        min={visitors.min}
        max={visitors.max}
        isIntegerOnly
        hasNumberSteppers
        value={plan.visitors}
        onChange={(value) => onChange({ ...plan, visitors: value ?? visitors.min })}
      />
      <NumberInput
        label={isStress ? "Seconds for each step" : "Seconds"}
        description={`From ${seconds.min} to ${seconds.max}`}
        min={seconds.min}
        max={seconds.max}
        isIntegerOnly
        hasNumberSteppers
        value={plan.seconds}
        onChange={(value) => onChange({ ...plan, seconds: value ?? seconds.min })}
      />
    </>
  );
}
