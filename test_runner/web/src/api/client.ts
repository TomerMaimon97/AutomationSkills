import { ApiError, type FieldProblem } from "./apiError";
import type { components } from "./schema";
import { VisitorChanges } from "./visitorChanges";
import { VisitorRecords } from "./visitorRecords";

export { ApiError };

type Schemas = components["schemas"];

export type CaseContent = Schemas["CaseContent"];
export type BugContent = Schemas["BugContent"];
export type CaseStep = Schemas["CaseStep"];
export type SiteSettings = Schemas["SiteSettings"];
export type ResultStatus = Schemas["ResultStatus"];
export type PageSummary = Schemas["PageSummary"];
export type SiteName = Schemas["SiteName"];
export type RunSummary = Schemas["RunSummary"];
export type RunList = Schemas["RunList"];
export type Run = Schemas["Run"];
export type RunResult = Schemas["RunResult"];
export type CaseResult = Schemas["CaseResult"];
export type AssistantQuestion = Schemas["AssistantQuestion"];
export type AssistantAnswer = Schemas["AssistantAnswer"];

export type Content = CaseContent | BugContent;

/** A stored item. The server's types for cases and bugs differ only in their content. */
export interface StoredRecord<C extends Content> extends Omit<Schemas["Record_CaseContent_"], "content"> {
  content: C;
}

export interface RecordList<C extends Content>
  extends Omit<Schemas["RecordList_CaseContent_"], "items"> {
  items: StoredRecord<C>[];
}

export interface Revision<C extends Content>
  extends Omit<Schemas["Revision_CaseContent_"], "content"> {
  content: C;
}

interface Refusal {
  detail?: string;
  fields?: FieldProblem[];
}

/**
 * Reads from our server, and asks its assistant. What visitors change stays in their browser, and
 * every answer already includes it.
 */
export class ApiClient {
  readonly changes = new VisitorChanges();
  private readonly records = new VisitorRecords(this.changes, (path, signal) =>
    this.send("GET", path, undefined, signal),
  );

  get<T>(path: string, signal?: AbortSignal): Promise<T> {
    return this.records.get(path, signal);
  }

  /** Read every page of a list of test cases or bugs. */
  all<T>(path: string, signal?: AbortSignal): Promise<T[]> {
    return this.records.all(path, signal);
  }

  /** Save a new test case or bug, or a new version of one. Nothing is sent. */
  async save<T>(path: string, data: unknown): Promise<T> {
    return (await this.records.save(path, data)) as T;
  }

  /** Remove a test case or bug from what this visitor sees. */
  remove(path: string): void {
    this.records.remove(path);
  }

  post<T>(path: string, data?: unknown, signal?: AbortSignal): Promise<T> {
    return this.send("POST", path, data, signal);
  }

  private async send<T>(
    method: string,
    path: string,
    data?: unknown,
    signal?: AbortSignal,
  ): Promise<T> {
    const headers: Record<string, string> = { Accept: "application/json" };
    if (data !== undefined) headers["Content-Type"] = "application/json";
    let answer: Response;
    try {
      answer = await fetch(path, {
        method,
        headers,
        body: data === undefined ? null : JSON.stringify(data),
        signal: signal ?? null,
      });
    } catch (error) {
      if (signal?.aborted) throw error;
      throw new ApiError(0, "The server cannot be reached. Check your connection and try again.");
    }
    if (answer.ok) return (await answer.json()) as T;
    const refusal = (await answer.json().catch(() => ({}))) as Refusal;
    throw new ApiError(
      answer.status,
      refusal.detail ?? "The server had a problem. Try again in a minute.",
      refusal.fields,
    );
  }
}
