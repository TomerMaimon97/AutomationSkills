import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

import { ApiClient, type SiteSettings } from "./client";

interface Session {
  api: ApiClient;
  hasAssistant: boolean;
}

const SessionContext = createContext<Session | null>(null);

/** Shares one connection to our server, and what this copy of it offers. */
export function SessionProvider({ children }: { children: ReactNode }) {
  const [hasAssistant, setHasAssistant] = useState(false);
  const api = useMemo(() => new ApiClient(), []);

  useEffect(() => {
    // Without the settings, the site works and only lacks the assistant.
    api.get<SiteSettings>("/api/settings").then(
      (settings) => setHasAssistant(settings.has_assistant),
      () => undefined,
    );
  }, [api]);

  return <SessionContext value={{ api, hasAssistant }}>{children}</SessionContext>;
}

export function useSession(): Session {
  const session = useContext(SessionContext);
  if (!session) throw new Error("useSession needs a SessionProvider");
  return session;
}
