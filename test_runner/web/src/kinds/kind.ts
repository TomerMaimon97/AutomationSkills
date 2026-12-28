import type { Content } from "../api/client";

export interface Option {
  value: string;
  label: string;
}

/** One field of a record, from which the form and the detail page are made. */
export interface Field {
  name: string;
  label: string;
  /** `words` is a list typed with commas; `steps` are the steps of a test case. */
  type: "line" | "text" | "choice" | "choices" | "words" | "steps";
  options?: Option[];
  help?: string;
  isRequired?: boolean;
}

export interface Column {
  name: string;
  label: string;
  width: number;
  /** Lists the records that share this value when it is clicked. */
  filter?: string;
}

/** Everything that differs between test cases and bugs. */
export interface Kind<C extends Content> {
  path: string;
  one: string;
  many: string;
  intro: string;
  create: string;
  empty: C;
  fields: Field[];
  /** The longest ID differs, such as TC-0001 and CATEGORY-DEFECT-01. */
  idWidth: number;
  columns: Column[];
  filters: { name: string; label: string; options: Option[] }[];
}

/** Turn a stored value such as `in_progress` into text such as "In progress". */
export function words(value: string): string {
  const text = value.replaceAll("_", " ");
  return text.charAt(0).toUpperCase() + text.slice(1);
}

/** Turn 1 and "bug" into "1 bug", and 2 into "2 bugs". */
export function counted(number: number, one: string): string {
  return `${number} ${one}${number === 1 ? "" : "s"}`;
}

export function options(...values: string[]): Option[] {
  return values.map((value) => ({ value, label: words(value) }));
}

export const SITES: Option[] = [
  { value: "toolshop", label: "Toolshop" },
  { value: "saucedemo", label: "SauceDemo" },
  { value: "test_runner", label: "Test Runner" },
];

export const PAGE_FIELD: Field = {
  name: "page",
  label: "Page",
  type: "line",
  isRequired: true,
  help: "Lower case, such as home or checkout",
};

export const ENVIRONMENTS = options("staging", "preprod", "prod");
