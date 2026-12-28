import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { matchPath, useLocation, useNavigate } from "react-router";

import { SITES } from "../kinds/kind";
import type { SiteName } from "./client";
import { useFilters } from "./useFilters";

/** The pages about one site or all of them. Their address says which. */
const LISTS = ["/cases", "/bugs", "/runs"];
const PAGES = ["/", ...LISTS, "/map", "/plans"];
const KEY = "site";

type Site = SiteName | "";

interface ChosenSite {
  /** Empty for all sites. */
  site: Site;
  choose: (site: Site) => void;
  /** The address of a page for the chosen site. */
  onSite: (path: string) => string;
}

const SiteContext = createContext<ChosenSite | null>(null);

/** The site chosen earlier in this tab. */
function kept(): Site {
  try {
    const site = sessionStorage.getItem(KEY);
    return SITES.some(({ value }) => value === site) ? (site as SiteName) : "";
  } catch {
    return ""; // The browser blocks storage.
  }
}

function keep(site: Site) {
  try {
    sessionStorage.setItem(KEY, site);
  } catch {
    // The choice then lasts until the page is loaded again.
  }
}

/** The list that a page of one record or run belongs to. Forms are left out. */
function listOf(pathname: string) {
  const page = matchPath("/:list/:id", pathname);
  const list = `/${page?.params.list}`;
  return page?.params.id !== "new" && LISTS.includes(list) ? list : undefined;
}

function address(path: string, site: Site) {
  return site ? `${path}?${new URLSearchParams({ site })}` : path;
}

/** Holds the site that the whole website is about, also on pages whose address lacks it. */
export function SiteProvider({ children }: { children: ReactNode }) {
  const { pathname } = useLocation();
  const { params, change } = useFilters();
  const navigate = useNavigate();
  const [remembered, setRemembered] = useState(kept);
  const isInAddress = PAGES.includes(pathname);
  const site = isInAddress ? ((params.get("site") ?? "") as Site) : remembered;
  if (site !== remembered) setRemembered(site);
  useEffect(() => keep(site), [site]);

  const choose = (next: Site) => {
    const list = listOf(pathname);
    if (isInAddress) change("site", next || null);
    // One record belongs to one site, so another site shows its list instead.
    else if (list) void navigate(address(list, next));
    // The launcher starts with this site. Leaving a form would lose what was typed.
    else setRemembered(next);
  };
  const onSite = (path: string) => address(path, site);
  return <SiteContext value={{ site, choose, onSite }}>{children}</SiteContext>;
}

export function useSite(): ChosenSite {
  const chosen = useContext(SiteContext);
  if (!chosen) throw new Error("useSite needs a SiteProvider");
  return chosen;
}
