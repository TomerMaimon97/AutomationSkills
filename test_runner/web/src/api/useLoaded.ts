import { useCallback, useEffect, useState } from "react";

import { useSession } from "./session";

interface Loaded<T> {
  data: T | null;
  error: Error | null;
  reload: () => void;
}

/** Read from the server whenever the path changes. The old data stays until the new arrives. */
export function useLoaded<T>(path: string): Loaded<T> {
  const { api } = useSession();
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const request = new AbortController();
    api.get<T>(path, request.signal).then(
      (answer) => {
        setData(answer);
        setError(null);
      },
      (problem: Error) => {
        if (!request.signal.aborted) setError(problem);
      },
    );
    return () => request.abort();
  }, [api, path, attempt]);

  return { data, error, reload: useCallback(() => setAttempt((count) => count + 1), []) };
}
