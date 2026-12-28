import { Banner } from "@astryxdesign/core/Banner";
import { Button } from "@astryxdesign/core/Button";

import { ApiError } from "../api/client";
import { words } from "../kinds/kind";

interface ProblemProps {
  title: string;
  error: Error;
  action?: { label: string; onClick: () => void };
}

/** Says what went wrong, and offers what to do about it. */
export function Problem({ title, error, action }: ProblemProps) {
  const fields = error instanceof ApiError ? error.fields : [];
  const details = fields.map(({ field, problem }) => {
    const name = field.replace(/^content\./, "");
    return `${words(name)}: ${problem}.`;
  });
  return (
    <div role="alert">
      <Banner
        status="error"
        title={title}
        description={[error.message, ...details].join(" ")}
        endContent={action && <Button label={action.label} onClick={action.onClick} />}
      />
    </div>
  );
}
