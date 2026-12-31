/** What the drawn shop shows: nothing yet, what was searched for, or the first list after all. */
export type Products = "loading" | "matching" | "mixed";

/** The bug that this test really found, and the test case that found it. */
export const BUG = "HOME-DEFECT-01";
export const CASE = "TC-0210";
export const QUERY = "pliers";

/** The steps of the test, with how long each is shown, in milliseconds. */
export const STEPS = [
  { id: "open", products: "loading", result: "passed", time: 1700 },
  { id: "search", products: "loading", result: "passed", time: 2300 },
  { id: "check", products: "matching", result: "passed", time: 2300 },
  { id: "late", products: "mixed", result: "passed", time: 2000 },
  { id: "found", products: "mixed", result: "failed", time: 1200 },
] as const satisfies readonly {
  id: string;
  products: Products;
  result: "passed" | "failed";
  time: number;
}[];

export type LiveStep = (typeof STEPS)[number];
