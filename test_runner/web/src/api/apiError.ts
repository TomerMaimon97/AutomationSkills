/** What is wrong with one field. */
export interface FieldProblem {
  field: string;
  problem: string;
}

/** An answer other than success, with a text for people. */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
    readonly fields: FieldProblem[] = [],
  ) {
    super(message);
  }
}
