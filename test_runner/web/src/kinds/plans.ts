import type { CaseContent } from "../api/client";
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

export interface Plan {
  id: string;
  name: string;
  goal: string;
  /** Chooses the cases, so that a new case joins its plans by itself. */
  includes: (content: CaseContent) => boolean;
}

/** A case can be part of several plans. The MCP server reads the same rules, in plans.py. */
export const PLANS: Plan[] = rules.map(
  ({ id, name, goal, sites = [], shop_pages = [], levels = [], tags = [] }: Rule) => ({
    id,
    name,
    goal,
    includes: (content) =>
      sites.includes(content.site) ||
      (content.site !== "test_runner" && shop_pages.includes(content.page)) ||
      levels.includes(content.level) ||
      (content.tags ?? []).some((tag) => tags.includes(tag)),
  }),
);
