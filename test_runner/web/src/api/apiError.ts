import type { Texts } from "../language/en";

/** What this website itself says about an error, in the language of the visitor. */
export type Reason = Exclude<keyof Texts["errors"], "server" | "fields">;

type FieldReason = keyof Texts["errors"]["fields"];

/** What is wrong with one field. */
export interface FieldProblem {
  field: string;
  /** Our own reason, or else the words of the server. */
  problem: FieldReason | (string & {});
  /** The most that the field may hold, when it holds more. */
  most?: number;
}

/** An answer other than success. Its message is a text of the server, or a reason of our own. */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: Reason | (string & {}),
    readonly fields: FieldProblem[] = [],
  ) {
    super(message);
  }
}

/** What went wrong, for people. A text of the server without a translation stays as it is. */
export function errorText({ message }: Error, { errors }: Texts): string {
  const own = (errors as Record<string, unknown>)[message];
  return typeof own === "string" ? own : (errors.server[message] ?? message);
}

/** What is wrong with a field, for people. */
export function fieldText({ problem, most = 0 }: FieldProblem, { errors }: Texts): string {
  const own = (errors.fields as Record<string, string | ((most: number) => string)>)[problem];
  if (own === undefined) return errors.server[problem] ?? problem;
  return typeof own === "string" ? own : own(most);
}
