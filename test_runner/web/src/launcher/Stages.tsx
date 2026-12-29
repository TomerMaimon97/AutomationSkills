import { Icon } from "@astryxdesign/core/Icon";
import { Spinner } from "@astryxdesign/core/Spinner";
import { VisuallyHidden } from "@astryxdesign/core/VisuallyHidden";
import { Check, Circle } from "lucide-react";

const STAGES = [
  { name: "Prepare", doing: "Preparing the environment" },
  { name: "Collect", doing: "Collecting tests" },
  { name: "Run", doing: "Running tests" },
  { name: "Report", doing: "Building the reports" },
];

/** The four stages of a launch, and which one it is in. */
export function Stages({ stage }: { stage: number }) {
  return (
    <>
      <ol className="stages">
        {STAGES.map(({ name }, index) => {
          const state = index < stage ? "done" : index === stage ? "active" : "waiting";
          return (
            <li key={name} data-state={state} aria-current={state === "active" ? "step" : undefined}>
              {state === "done" && <Icon icon={Check} size="sm" color="inherit" />}
              {state === "active" && <Spinner size="sm" aria-label="Busy" />}
              {state === "waiting" && <Icon icon={Circle} size="sm" color="inherit" />}
              <span>{name}</span>
            </li>
          );
        })}
      </ol>
      <VisuallyHidden>
        <span role="status">{STAGES[stage]?.doing}</span>
      </VisuallyHidden>
    </>
  );
}
