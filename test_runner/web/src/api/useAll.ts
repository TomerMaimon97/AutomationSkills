import { useEffect, useState } from "react";

import type { ApiClient } from "./client";
import { useSession } from "./session";

interface Page<T> {
  items: T[];
  total: number;
  page_size: number;
}

/** Read every page of a list. */
export async function readAll<T>(api: ApiClient, path: string, signal?: AbortSignal): Promise<T[]> {
  const address = (page: number) => `${path}${path.includes("?") ? "&" : "?"}page=${page}`;
  const first = await api.get<Page<T>>(address(1), signal);
  const pages = Math.ceil(first.total / first.page_size);
  const others = await Promise.all(
    Array.from({ length: Math.max(0, pages - 1) }, (_, index) =>
      api.get<Page<T>>(address(index + 2), signal),
    ),
  );
  return [first, ...others].flatMap(({ items }) => items);
}

/** The whole list at a path. Unlike `useLoaded`, it never shows the list of another path. */
export function useAll<T>(path: string) {
  const { api } = useSession();
  const [loaded, setLoaded] = useState<{ path: string; items?: T[]; error?: Error }>();
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const request = new AbortController();
    readAll<T>(api, path, request.signal).then(
      (items) => setLoaded({ path, items }),
      (error: Error) => {
        if (!request.signal.aborted) setLoaded({ path, error });
      },
    );
    return () => request.abort();
  }, [api, path, attempt]);

  const current = loaded?.path === path ? loaded : undefined;
  return {
    items: current?.items,
    error: current?.error,
    reload: () => setAttempt((count) => count + 1),
  };
}
