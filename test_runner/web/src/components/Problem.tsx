import { Banner } from "@astryxdesign/core/Banner";
import { Button } from "@astryxdesign/core/Button";

import { errorText, fieldText } from "../api/apiError";
import { ApiError } from "../api/client";
import { words } from "../kinds/kind";
import { useLanguage } from "../language/Language";

interface ProblemProps {
  title: string;
  error: Error;
  action?: { label: string; onClick: () => void };
}

/** Says what went wrong, and offers what to do about it. */
export function Problem({ title, error, action }: ProblemProps) {
  const { texts } = useLanguage();
  const names: Record<string, string> = { ...texts.records.fields, name: texts.plans.name, goal: texts.plans.goal };
  const fields = error instanceof ApiError ? error.fields : [];
  const details = fields.map((field) => {
    const name = field.field.replace(/^content\./, "");
    return `${names[name] ?? words(name)}: ${fieldText(field, texts)}.`;
  });
  return (
    <div role="alert">
      <Banner
        status="error"
        title={title}
        description={[errorText(error, texts), ...details].join(" ")}
        endContent={action && <Button label={action.label} onClick={action.onClick} />}
      />
    </div>
  );
}
