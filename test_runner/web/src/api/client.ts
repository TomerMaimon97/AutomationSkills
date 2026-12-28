import type { components } from "./schema";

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
  fields?: { field: string; problem: string }[];
}

/** An answer other than success, with a text for people. */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
    readonly fields: { field: string; problem: string }[] = [],
  ) {
    super(message);
  }
}

const LAST_CHANGE = "last-change";

/** When this tab last saved something. */
function lastChange(): string | null {
  try {
    return sessionStorage.getItem(LAST_CHANGE);
  } catch {
    return null; // The browser blocks storage.
  }
}

/** Sends requests to our server. Everyone can read, change records and ask the assistant. */
export class ApiClient {
  private changed = lastChange();

  /**
   * The network keeps public answers for half a minute. After a change, a new address makes
   * sure that this tab reads what it saved.
   */
  get<T>(path: string, signal?: AbortSignal): Promise<T> {
    const mark = path.includes("?") ? "&" : "?";
    const fresh = this.changed ? `${path}${mark}changed=${this.changed}` : path;
    return this.send("GET", fresh, undefined, signal);
  }

  /** Save a new record, or a new version of one. */
  async save<T>(method: "POST" | "PUT", path: string, data: unknown): Promise<T> {
    const answer = await this.send<T>(method, path, data);
    this.changed = String(Date.now());
    try {
      sessionStorage.setItem(LAST_CHANGE, this.changed);
    } catch {
      // It then counts until the page is loaded again.
    }
    return answer;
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
