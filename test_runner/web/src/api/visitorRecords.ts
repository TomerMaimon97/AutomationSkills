import { ApiError } from "./apiError";
import { checkedContent } from "./checks";
import type { Content, RecordList, Revision, StoredRecord } from "./client";
import { OWN, type ListName, type VisitorChanges } from "./visitorChanges";

type Item = StoredRecord<Content>;
type Read = <T>(path: string, signal?: AbortSignal) => Promise<T>;

const PAGE_SIZE = 50;
/** A list, or one record of it with its history or results. */
const ADDRESS = /^\/api\/(cases|bugs)(?:\/([^/?]+))?(?:\/(history|results))?(?:\?(.*))?$/;
/** Filters whose value must equal a field. */
const EQUAL: Record<string, string> = {
  site: "site",
  page_name: "page",
  level: "level",
  status: "status",
  severity: "severity",
  source: "source",
};
/** Filters whose value must be in a list. */
const INCLUDED: Record<string, string> = { tag: "tags", test_case: "test_cases" };

/** Decide like `as_search` of the filters on the server, for records that it does not know. */
function matches({ id, content, linked_test }: Item, filters: URLSearchParams): boolean {
  const fields = content as unknown as Record<string, unknown>;
  const isArchived = filters.get("archived") === "true";
  const search = (filters.get("search") ?? "").trim().toLowerCase();
  const automation = filters.get("automation");
  return (
    Boolean(content.archived) === isArchived &&
    `${id} ${content.title}`.toLowerCase().includes(search) &&
    (!automation || (automation === "automated") === Boolean(linked_test)) &&
    Object.entries(EQUAL).every(([filter, field]) => {
      const value = filters.get(filter);
      return !value || fields[field] === value;
    }) &&
    Object.entries(INCLUDED).every(([filter, field]) => {
      const value = filters.get(filter);
      return !value || ((fields[field] as string[] | undefined) ?? []).includes(value);
    })
  );
}

/** Shows the shared records of the server with the visitor's own changes on top. */
export class VisitorRecords {
  constructor(
    private readonly changes: VisitorChanges,
    private readonly read: Read,
  ) {}

  /** Answer like the server does, but with the changes made in this browser. */
  async get<T>(path: string, signal?: AbortSignal): Promise<T> {
    const [, list, id, part, query] = ADDRESS.exec(path) ?? [];
    if (!list) return this.read<T>(path, signal);
    const name = list as ListName;
    let answer: unknown;
    if (!id) answer = await this.page(name, path, new URLSearchParams(query), signal);
    else if (part === "history") answer = await this.history(name, decodeURIComponent(id), path, signal);
    else if (part === "results") answer = await this.results(name, decodeURIComponent(id), path, signal);
    else answer = await this.one(name, decodeURIComponent(id), path, signal);
    return answer as T;
  }

  /** Every record of a list, from all its pages. */
  async all<T>(path: string, signal?: AbortSignal): Promise<T[]> {
    const [, list, , , query] = ADDRESS.exec(path) ?? [];
    const filters = new URLSearchParams(query);
    const shared = await this.shared(`/api/${list}`, filters, signal);
    return this.merged(list as ListName, shared, filters) as unknown as T[];
  }

  /** Save a new record, or a new version of one, in this browser only. */
  async save(path: string, data: unknown): Promise<Item> {
    const [, list, id] = ADDRESS.exec(path) ?? [];
    const name = list as ListName;
    const now = new Date().toISOString();
    if (!id) {
      const content = checkedContent(data as Content);
      const made = { created_at: now, created_by: "visitor", updated_at: now, updated_by: "visitor" } as const;
      const record = { id: this.changes.newId(name), content, linked_test: null, version: 1, ...made };
      this.changes.keep(name, record);
      return record;
    }
    const update = data as { version: number; content: Content };
    const content = checkedContent(update.content);
    const current = await this.one(name, decodeURIComponent(id), path);
    if (current.version !== update.version)
      throw new ApiError(409, "This was changed after you opened it. Reload it and try again.");
    const version = current.version + 1;
    const record: Item = { ...current, content, version, updated_at: now, updated_by: "visitor" };
    this.changes.keep(name, record);
    return record;
  }

  remove(path: string): void {
    const [, list, id] = ADDRESS.exec(path) ?? [];
    if (list && id) this.changes.remove(list as ListName, decodeURIComponent(id));
  }

  private changed(list: ListName, id: string) {
    const found = this.changes.read()[list][id];
    if (found && !found.record) throw new ApiError(404, "There is nothing with this ID.");
    return found;
  }

  private async one(list: ListName, id: string, path: string, signal?: AbortSignal): Promise<Item> {
    return this.changed(list, id)?.record ?? this.read<Item>(path, signal);
  }

  private async history(list: ListName, id: string, path: string, signal?: AbortSignal) {
    const own = this.changed(list, id)?.revisions ?? [];
    if (own.length > 0 && id.startsWith(OWN)) return own;
    const shared = await this.read<Revision<Content>[]>(path, signal);
    const first = own.at(-1)?.version ?? Infinity;
    // The shared record can have newer versions than the one that was changed here.
    return [...own, ...shared.filter(({ version }) => version < first)];
  }

  private async results(list: ListName, id: string, path: string, signal?: AbortSignal) {
    // No run can hold a case that exists only in this browser.
    return this.changed(list, id) && id.startsWith(OWN) ? [] : this.read<unknown>(path, signal);
  }

  private async page(
    list: ListName,
    path: string,
    filters: URLSearchParams,
    signal?: AbortSignal,
  ): Promise<RecordList<Content>> {
    if (Object.keys(this.changes.read()[list]).length === 0) return this.read(path, signal);
    // A change can move a record to another page, so the pages are made again.
    const shared = await this.shared(`/api/${list}`, filters, signal);
    const items = this.merged(list, shared, filters);
    const page = Number(filters.get("page") ?? 1);
    return {
      items: items.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE),
      total: items.length,
      page,
      page_size: PAGE_SIZE,
    };
  }

  /** Replace what was changed here in a list from the server. */
  private merged(list: ListName, shared: Item[], filters: URLSearchParams): Item[] {
    const changed = this.changes.read()[list];
    const own = Object.values(changed).flatMap(({ record }) =>
      record && matches(record, filters) ? [record] : [],
    );
    if (Object.keys(changed).length === 0) return shared;
    return [...shared.filter(({ id }) => !(id in changed)), ...own].sort((one, other) =>
      one.id.localeCompare(other.id, "en", { numeric: true }),
    );
  }

  private async shared(path: string, filters: URLSearchParams, signal?: AbortSignal) {
    const address = (page: number) => {
      const query = new URLSearchParams(filters);
      query.set("page", String(page));
      return `${path}?${query}`;
    };
    const first = await this.read<RecordList<Content>>(address(1), signal);
    const others = await Promise.all(
      Array.from({ length: Math.max(0, Math.ceil(first.total / first.page_size) - 1) }, (_, index) =>
        this.read<RecordList<Content>>(address(index + 2), signal),
      ),
    );
    return [first, ...others].flatMap(({ items }) => items);
  }
}
