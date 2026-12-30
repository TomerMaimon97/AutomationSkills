import type { CaseContent, StoredRecord } from "../api/client";
import type { PlanChange } from "../api/visitorChanges";
import rules from "./plans.json";

/** Its lists choose the cases. Test Runner has pages with the same names as the shops. */
interface Rule {
  id: string;
  name: string;
  goal: string;
  sites?: string[];
  shop_pages?: string[];
  levels?: string[];
  tags?: string[];
}

type Case = StoredRecord<CaseContent>;

export interface Plan {
  id: string;
  name: string;
  goal: string;
  /** Whether this visitor added or changed it. */
  isChanged: boolean;
  includes: (record: Case) => boolean;
}

/** A new case joins its plans by itself. The MCP server reads the same rules, in plans.py. */
function fits(rule: Rule, content: CaseContent): boolean {
  const { sites = [], shop_pages = [], levels = [], tags = [] } = rule;
  return (
    sites.includes(content.site) ||
    (content.site !== "test_runner" && shop_pages.includes(content.page)) ||
    levels.includes(content.level) ||
    (content.tags ?? []).some((tag) => tags.includes(tag))
  );
}

/** The plans of the website with the changes of this visitor. A case can be in several. */
export function plansWith(changes: Record<string, PlanChange>): Plan[] {
  const known: Rule[] = rules;
  const added = Object.keys(changes)
    .filter((id) => !known.some((rule) => rule.id === id))
    .map((id): Rule => ({ id, name: id, goal: "" }));
  return [...known, ...added].flatMap((rule): Plan[] => {
    const change = changes[rule.id];
    if (change?.isRemoved) return [];
    return [
      {
        id: rule.id,
        name: change?.name ?? rule.name,
        goal: change?.goal ?? rule.goal,
        isChanged: change !== undefined,
        includes: ({ id, content }) =>
          change?.added.includes(id) || (fits(rule, content) && !change?.removed.includes(id)),
      },
    ];
  });
}

/** Put cases in a plan. */
export function withCases(plan: PlanChange, ids: string[]): PlanChange {
  return {
    ...plan,
    added: [...new Set([...plan.added, ...ids])],
    removed: plan.removed.filter((id) => !ids.includes(id)),
  };
}

/** Take a case out of a plan. */
export function withoutCase(plan: PlanChange, id: string): PlanChange {
  return {
    ...plan,
    added: plan.added.filter((other) => other !== id),
    removed: [...new Set([...plan.removed, id])],
  };
}
