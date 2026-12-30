import type { PageSummary } from "../api/client";

export type Totals = Pick<PageSummary, "cases" | "automated" | "open_bugs">;

/** Add up the numbers of some pages. */
export function add(pages: PageSummary[]): Totals {
  const sum = (field: keyof Totals) => pages.reduce((total, page) => total + page[field], 0);
  return { cases: sum("cases"), automated: sum("automated"), open_bugs: sum("open_bugs") };
}

/** The automated share in percent. */
export function automatedShare({ cases, automated }: Totals): number {
  return cases ? Math.round((100 * automated) / cases) : 0;
}
