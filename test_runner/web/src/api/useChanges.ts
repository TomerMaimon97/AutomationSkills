import { useMemo, useSyncExternalStore } from "react";

import { useSession } from "./session";
import { parseChanges } from "./visitorChanges";

/** What this visitor changed, kept up to date. */
export function useChanges() {
  const { api } = useSession();
  const text = useSyncExternalStore(api.changes.subscribe, api.changes.text);
  return useMemo(() => {
    const { cases, bugs, plans } = parseChanges(text);
    const hasAny = [cases, bugs, plans].some((part) => Object.keys(part).length > 0);
    return { plans, hasAny };
  }, [text]);
}
