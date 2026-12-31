import { ApiError, type FieldProblem } from "./apiError";
import type { CaseStep, Content } from "./client";

/*
 * The limits of the server, in types/text.py, cases_page.py and bugs_page.py. The server never
 * sees what visitors save, so the browser checks it.
 */
const TITLE = 200;
const GOAL = 500;
const TEXT = 4000;
const MOST_WORDS = 20;
const MOST_STEPS = 50;
const SLUG = /^[a-z0-9][a-z0-9-]{0,39}$/;
const IDENTIFIER = /^[A-Z][A-Z0-9-]{0,39}$/;
const CONTROL = /[^\P{Cc}\n\r\t]/u;

const TEXTS = [
  "description",
  "preconditions",
  "test_data",
  "steps_to_reproduce",
  "expected",
  "actual",
];
const WORDS = { tags: SLUG, requirements: IDENTIFIER, test_cases: IDENTIFIER };

type Problem = Omit<FieldProblem, "field"> | null;

function textProblem(text: string, most: number): Problem {
  if (text.length > most) return { problem: "tooLong", most };
  return CONTROL.test(text) ? { problem: "control" } : null;
}

function titleProblem(text: string, most = TITLE): Problem {
  return text ? textProblem(text, most) : { problem: "needed" };
}

function refuse(problems: Record<string, Problem>): void {
  const fields = Object.entries(problems).flatMap(([field, problem]): FieldProblem[] =>
    problem ? [{ field, ...problem }] : [],
  );
  if (fields.length > 0) throw new ApiError(422, "invalid", fields);
}

/** Return the content without spaces around its texts, or say which fields are wrong. */
export function checkedContent<C extends Content>(content: C): C {
  const fields: Record<string, unknown> = { ...content };
  const problems: Record<string, Problem> = {};

  fields.title = content.title.trim();
  problems.title = titleProblem(fields.title as string);
  problems.page = SLUG.test(content.page) ? null : { problem: "page" };
  for (const name of TEXTS) {
    if (typeof fields[name] !== "string") continue;
    fields[name] = fields[name].trim();
    problems[name] = textProblem(fields[name] as string, TEXT);
  }
  for (const [name, pattern] of Object.entries(WORDS)) {
    const words = (fields[name] as string[] | undefined) ?? [];
    if (words.length > MOST_WORDS) problems[name] = { problem: "tooMany", most: MOST_WORDS };
    else if (!words.every((word) => pattern.test(word))) problems[name] = { problem: name };
  }
  if (Array.isArray(fields.steps)) {
    const steps = (fields.steps as CaseStep[]).map(({ action, expected }) => ({
      action: action.trim(),
      expected: expected.trim(),
    }));
    fields.steps = steps;
    problems.steps =
      steps.length > MOST_STEPS
        ? { problem: "tooMany", most: MOST_STEPS }
        : (steps
            .flatMap(({ action, expected }) => [action, expected])
            .map((text) => textProblem(text, TEXT))
            .find(Boolean) ?? null);
  }
  refuse(problems);
  return fields as unknown as C;
}

/** The same for the name and the goal of a test plan. */
export function checkedPlan(plan: { name: string; goal: string }) {
  const name = plan.name.trim();
  const goal = plan.goal.trim();
  refuse({ name: titleProblem(name), goal: textProblem(goal, GOAL) });
  return { name, goal };
}
