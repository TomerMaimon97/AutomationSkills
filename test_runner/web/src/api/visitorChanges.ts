import { ApiError } from "./apiError";
import type { Content, Revision, StoredRecord } from "./client";

/** The lists of records that visitors can change. */
export type ListName = "cases" | "bugs";

/** A record that was added, changed or removed here. */
export interface ChangedRecord<C extends Content = Content> {
  /** Null when it is removed. */
  record: StoredRecord<C> | null;
  /** The versions made here, newest first. */
  revisions: Revision<C>[];
}

/** What differs from the rules of a plan. A plan without rules was added here. */
export interface PlanChange {
  name?: string;
  goal?: string;
  /** The IDs of cases that were put in or taken out by hand. */
  added: string[];
  removed: string[];
  isRemoved?: boolean;
}

export interface Changes {
  cases: Record<string, ChangedRecord>;
  bugs: Record<string, ChangedRecord>;
  plans: Record<string, PlanChange>;
  /** The last number given to each kind of new item. */
  numbers: Record<string, number>;
}

const KEY = "visitor-changes";
/** Real IDs never start like this, so a new item never hides one. */
export const OWN = "MY-";
const NEW_IDS = { cases: "TC", bugs: "BUG", plans: "PLAN" };
const MOST_REVISIONS = 50;

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

/** Read what was stored. Whatever is not ours or not readable counts as no changes. */
export function parseChanges(text: string): Changes {
  let stored: unknown;
  try {
    stored = JSON.parse(text);
  } catch {
    stored = null;
  }
  const part = <T>(name: keyof Changes) => {
    const value = isObject(stored) ? stored[name] : null;
    return (isObject(value) ? value : {}) as Record<string, T>;
  };
  return {
    cases: part("cases"),
    bugs: part("bugs"),
    plans: part("plans"),
    numbers: part("numbers"),
  };
}

/**
 * Everything that a visitor added, changed or removed.
 *
 * This is only an example website, so visitors can try every action, but what they do stays in
 * the local storage of their own browser. It never reaches our database, and nobody else sees it.
 */
export class VisitorChanges {
  private readonly listeners = new Set<() => void>();

  /** The stored text, which is the same until something changes. */
  readonly text = (): string => {
    try {
      return localStorage.getItem(KEY) ?? "";
    } catch {
      return ""; // The browser blocks storage.
    }
  };

  /** Call this back after every change, also one made in another tab. */
  readonly subscribe = (listener: () => void): (() => void) => {
    this.listeners.add(listener);
    window.addEventListener("storage", listener);
    return () => {
      this.listeners.delete(listener);
      window.removeEventListener("storage", listener);
    };
  };

  read(): Changes {
    return parseChanges(this.text());
  }

  /** Keep a new version of a record. */
  keep(list: ListName, record: StoredRecord<Content>): void {
    this.update((changes) => {
      const { version, content, updated_by: author, updated_at: saved_at } = record;
      const earlier = changes[list][record.id]?.revisions ?? [];
      const revisions = [{ version, content, author, saved_at }, ...earlier];
      changes[list][record.id] = { record, revisions: revisions.slice(0, MOST_REVISIONS) };
    });
  }

  remove(list: ListName, id: string): void {
    this.update((changes) => {
      if (id.startsWith(OWN)) delete changes[list][id];
      else changes[list][id] = { record: null, revisions: [] };
    });
  }

  /** Change a plan, or add one when there is no ID. */
  changePlan(id: string | null, change: (plan: PlanChange) => PlanChange): void {
    const known = id ?? this.newId("plans");
    this.update((changes) => {
      changes.plans[known] = change(changes.plans[known] ?? { added: [], removed: [] });
    });
  }

  removePlan(id: string): void {
    this.update((changes) => {
      if (id.startsWith(OWN)) delete changes.plans[id];
      else changes.plans[id] = { added: [], removed: [], isRemoved: true };
    });
  }

  /** Return an ID that was never given before in this browser. */
  newId(kind: keyof typeof NEW_IDS): string {
    const number = (this.read().numbers[kind] ?? 0) + 1;
    this.update((changes) => {
      changes.numbers[kind] = number;
    });
    return `${OWN}${NEW_IDS[kind]}-${number}`;
  }

  /** Forget everything, so that the website shows only the shared records again. */
  undoAll(): void {
    try {
      localStorage.removeItem(KEY);
    } catch {
      // Then nothing was stored either.
    }
    this.tell();
  }

  private update(change: (changes: Changes) => void): void {
    const changes = this.read();
    change(changes);
    try {
      localStorage.setItem(KEY, JSON.stringify(changes));
    } catch {
      throw new ApiError(
        0,
        "Your browser could not save this. Its storage is full or blocked for this website.",
      );
    }
    this.tell();
  }

  private tell(): void {
    this.listeners.forEach((listener) => listener());
  }
}
