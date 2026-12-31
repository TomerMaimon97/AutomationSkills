import type { Content } from "../api/client";
import type { Texts } from "../language/en";

export interface Option {
  value: string;
  label: string;
}

export type FieldName = keyof Texts["records"]["fields"];

/** One field of a record, from which the form and the detail page are made. */
export interface Field {
  name: FieldName;
  /** `words` is a list typed with commas; `steps` are the steps of a test case. */
  type: "line" | "text" | "choice" | "choices" | "words" | "steps";
  /** The values to choose from. */
  options?: string[];
  help?: keyof Texts["records"]["help"];
  isRequired?: boolean;
}

export interface Column {
  name: FieldName;
  width: number;
  /** Lists the records that share this value when it is clicked. */
  filter?: string;
}

/** Everything that differs between test cases and bugs, except their texts. */
export interface Kind<C extends Content> {
  path: "cases" | "bugs";
  empty: C;
  fields: Field[];
  /** The longest ID differs, such as TC-0001 and CATEGORY-DEFECT-01. */
  idWidth: number;
  columns: Column[];
  filters: { name: FieldName; options: string[] }[];
}

/** Turn a stored value such as `in_progress` into text such as "In progress". */
export function words(value: string): string {
  const text = value.replaceAll("_", " ");
  return text.charAt(0).toUpperCase() + text.slice(1);
}

/** Names that are the same in every language, and that `words` would write wrongly. */
const NAMES: Record<string, string> = { saucedemo: "SauceDemo", test_runner: "Test Runner", webkit: "WebKit" };

/** The name of a site or a browser. */
export function nameOf(value: string): string {
  return NAMES[value] ?? words(value);
}

/** The text of a fixed value, such as a status. Without one, the value itself. */
export function valueText(value: string, { values }: Texts): string {
  return (values as Record<string, string>)[value] ?? nameOf(value);
}

/** Fixed values with their texts, for a form or a filter. */
export function options(values: readonly string[], texts: Texts): Option[] {
  return values.map((value) => ({ value, label: valueText(value, texts) }));
}

export const SITES = ["toolshop", "saucedemo", "test_runner"];
/** The same in every language, so they need no texts. */
export const SITE_OPTIONS: Option[] = SITES.map((value) => ({ value, label: nameOf(value) }));

export const PAGE_FIELD: Field = { name: "page", type: "line", isRequired: true, help: "page" };

export const ENVIRONMENTS = ["staging", "preprod", "prod"];
