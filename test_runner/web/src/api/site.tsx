import { createContext, useContext, useState, type ReactNode } from "react";
import { useLocation, useSearchParams } from "react-router";

import type { SiteName } from "./client";

/** The pages that show one site or all of them. Their address says which. */
const PAGES = ["/", "/cases", "/bugs", "/runs", "/map"];

interface ChosenSite {
  /** Empty for all sites. */
  site: SiteName | "";
  /** Whether this page can show one site only. */
  canChoose: boolean;
  /** The address of a page for the chosen site. */
  onSite: (path: string) => string;
}

const SiteContext = createContext<ChosenSite | null>(null);

/** Remembers the chosen site while a page without a choice is open, such as one test case. */
export function SiteProvider({ children }: { children: ReactNode }) {
  const { pathname } = useLocation();
  const [params] = useSearchParams();
  const [remembered, setRemembered] = useState<SiteName | "">("");
  const canChoose = PAGES.includes(pathname);
  const site = canChoose ? ((params.get("site") ?? "") as SiteName | "") : remembered;
  if (site !== remembered) setRemembered(site);
  const onSite = (path: string) => (site ? `${path}?${new URLSearchParams({ site })}` : path);
  return <SiteContext value={{ site, canChoose, onSite }}>{children}</SiteContext>;
}

export function useSite(): ChosenSite {
  const chosen = useContext(SiteContext);
  if (!chosen) throw new Error("useSite needs a SiteProvider");
  return chosen;
}
