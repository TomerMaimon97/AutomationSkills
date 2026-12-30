import { useEffect, useState } from "react";

import { useSession } from "./session";

/** The whole list of test cases or bugs at a path. Unlike `useLoaded`, it never shows the list of another path. */
export function useAll<T>(path: string) {
  const { api } = useSession();
  const [loaded, setLoaded] = useState<{ path: string; items?: T[]; error?: Error }>();
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const request = new AbortController();
    api.all<T>(path, request.signal).then(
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
