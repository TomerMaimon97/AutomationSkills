import { NumberInput } from "@astryxdesign/core/NumberInput";

import { useLanguage } from "../language/Language";
import { LOAD_LIMITS, STEPS, type LoadKind, type LoadPlan } from "./loadRun";

interface LoadFieldsProps {
  kind: LoadKind;
  plan: LoadPlan;
  onChange: (plan: LoadPlan) => void;
}

/** How many visitors a load or stress launch sends, and for how long. */
export function LoadFields({ kind, plan, onChange }: LoadFieldsProps) {
  const { load } = useLanguage().texts.launcher;
  const { visitors, seconds } = LOAD_LIMITS[kind];
  const isStress = kind === "stress";
  return (
    <>
      <NumberInput
        label={isStress ? load.mostVisitors : load.visitors}
        description={
          isStress
            ? load.stepsHelp(STEPS, visitors.min, visitors.max)
            : load.visitorsHelp(visitors.max)
        }
        min={visitors.min}
        max={visitors.max}
        isIntegerOnly
        hasNumberSteppers
        value={plan.visitors}
        onChange={(value) => onChange({ ...plan, visitors: value ?? visitors.min })}
      />
      <NumberInput
        label={isStress ? load.secondsPerStep : load.seconds}
        description={load.secondsHelp(seconds.min, seconds.max)}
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
