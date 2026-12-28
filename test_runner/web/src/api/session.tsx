import type { SupabaseClient } from "@supabase/supabase-js";
import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

import { ApiClient, type SignIn } from "./client";

export type Provider = "google" | "github";

interface Session {
  api: ApiClient;
  isSignedIn: boolean;
  canEdit: boolean;
  isLocal: boolean;
  hasAssistant: boolean;
  signIn: (provider: Provider) => Promise<void>;
  signOut: () => Promise<void>;
}

const LOCAL_TOKEN = "local-token";
const SessionContext = createContext<Session | null>(null);

/** Connect to Supabase, which is loaded only when it is used. */
async function connect({ url, key }: SignIn): Promise<SupabaseClient> {
  const { createClient } = await import("@supabase/supabase-js");
  // Session storage is emptied when the tab closes, so a sign-in is not left behind.
  return createClient(url, key, { auth: { flowType: "pkce", storage: window.sessionStorage } });
}

export function SessionProvider({ children }: { children: ReactNode }) {
  const [settings, setSettings] = useState<SignIn | null>(null);
  const [supabase, setSupabase] = useState<SupabaseClient | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [canEdit, setCanEdit] = useState(false);
  const api = useMemo(() => new ApiClient(token), [token]);

  useEffect(() => {
    // Reading needs no sign-in, so without these settings the site still works.
    new ApiClient().get<SignIn>("/api/sign-in").then(setSettings, () => undefined);
  }, []);

  useEffect(() => {
    if (!settings) return;
    if (settings.is_local) {
      setToken(sessionStorage.getItem(LOCAL_TOKEN));
      return;
    }
    let isCurrent = true;
    let stop = () => {};
    void connect(settings).then((client) => {
      if (!isCurrent) return;
      setSupabase(client);
      const { data } = client.auth.onAuthStateChange((_event, session) =>
        setToken(session?.access_token ?? null),
      );
      stop = () => data.subscription.unsubscribe();
    });
    return () => {
      isCurrent = false;
      stop();
    };
  }, [settings]);

  useEffect(() => {
    setCanEdit(false);
    if (!token) return;
    const request = new AbortController();
    api.get<{ can_edit: boolean }>("/api/me", request.signal).then(
      (visitor) => setCanEdit(visitor.can_edit),
      () => undefined,
    );
    return () => request.abort();
  }, [api, token]);

  const session: Session = {
    api,
    isSignedIn: token !== null,
    canEdit,
    isLocal: settings?.is_local ?? false,
    hasAssistant: settings?.has_assistant ?? false,
    signIn: async (provider) => {
      if (settings?.is_local) {
        const answer = await api.post<{ token: string }>("/api/local-sign-in");
        sessionStorage.setItem(LOCAL_TOKEN, answer.token);
        setToken(answer.token);
        return;
      }
      const answer = await supabase?.auth.signInWithOAuth({
        provider,
        options: { redirectTo: window.location.origin },
      });
      if (!answer || answer.error) throw new Error("Signing in did not work. Try again.");
    },
    signOut: async () => {
      sessionStorage.removeItem(LOCAL_TOKEN);
      await supabase?.auth.signOut();
      setToken(null);
    },
  };
  return <SessionContext value={session}>{children}</SessionContext>;
}

export function useSession(): Session {
  const session = useContext(SessionContext);
  if (!session) throw new Error("useSession needs a SessionProvider");
  return session;
}
