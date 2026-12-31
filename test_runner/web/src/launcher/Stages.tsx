import { Icon } from "@astryxdesign/core/Icon";
import { Spinner } from "@astryxdesign/core/Spinner";
import { VisuallyHidden } from "@astryxdesign/core/VisuallyHidden";
import { Check, Circle } from "lucide-react";

import { useLanguage } from "../language/Language";

const STAGES = ["prepare", "collect", "run", "report"] as const;

/** The four stages of a launch, and which one it is in. */
export function Stages({ stage }: { stage: number }) {
  const { launcher, common } = useLanguage().texts;
  const current = STAGES[stage];
  return (
    <>
      <ol className="stages">
        {STAGES.map((name, index) => {
          const state = index < stage ? "done" : index === stage ? "active" : "waiting";
          return (
            <li key={name} data-state={state} aria-current={state === "active" ? "step" : undefined}>
              {state === "done" && <Icon icon={Check} size="sm" color="inherit" />}
              {state === "active" && <Spinner size="sm" aria-label={common.busy} />}
              {state === "waiting" && <Icon icon={Circle} size="sm" color="inherit" />}
              <span>{launcher.stages[name].name}</span>
            </li>
          );
        })}
      </ol>
      <VisuallyHidden>
        <span role="status">{current && launcher.stages[current].doing}</span>
      </VisuallyHidden>
    </>
  );
}
