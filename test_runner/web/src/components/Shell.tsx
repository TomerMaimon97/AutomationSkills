import { AppShell } from "@astryxdesign/core/AppShell";
import { useMediaQuery } from "@astryxdesign/core/hooks";
import { Icon } from "@astryxdesign/core/Icon";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { TopNav, TopNavHeading, TopNavItem } from "@astryxdesign/core/TopNav";
import {
  Blocks,
  Bug,
  CirclePlay,
  ClipboardList,
  LayoutDashboard,
  ListChecks,
  Rocket,
  UserRound,
  Waypoints,
} from "lucide-react";
import { Suspense, useLayoutEffect, ViewTransition } from "react";
import { Outlet, useLocation, useNavigationType } from "react-router";

import { SiteProvider, useSite } from "../api/site";
import { DetectiveProvider } from "../detective/Detective";
import { useLanguage } from "../language/Language";
import { LanguageSwitch } from "../language/LanguageSwitch";
import { ColorModeButton } from "./ColorModeButton";
import { SiteSwitch } from "./SiteSwitch";

const PAGES = [
  { path: "/about", name: "about", icon: UserRound },
  { path: "/cases", name: "cases", icon: ClipboardList },
  { path: "/plans", name: "plans", icon: ListChecks },
  { path: "/bugs", name: "bugs", icon: Bug },
  { path: "/runs", name: "runs", icon: CirclePlay },
  { path: "/map", name: "map", icon: Waypoints },
  { path: "/launcher", name: "launcher", icon: Rocket },
  { path: "/integrations", name: "integrations", icon: Blocks },
] as const;

/** Too narrow for one row, so the switch gets its own. */
const NARROW = "(width < 80rem)";
/** Room for one row, but only without the icons of the pages. */
const TIGHT = "(width < 96rem)";

export function Shell() {
  return (
    <SiteProvider>
      <DetectiveProvider>
        <Frame />
      </DetectiveProvider>
    </SiteProvider>
  );
}

function Frame() {
  const { pathname } = useLocation();
  const navigation = useNavigationType();
  const { onSite } = useSite();
  const { shell } = useLanguage().texts;
  const isNarrow = useMediaQuery(NARROW);
  const isTight = useMediaQuery(TIGHT);

  // A new page starts at its top, and so at its first section. Going back or reloading is "POP",
  // where the browser returns to the old place. A filter changes no path, so nothing moves.
  useLayoutEffect(() => {
    if (navigation !== "POP") window.scrollTo({ top: 0, behavior: "instant" });
  }, [pathname]);
  return (
    <AppShell
      height="auto"
      variant="wash"
      mobileNav={{ breakpoint: "lg" }}
      topNav={
        <>
          <TopNav
            className="sliding"
            heading={<TopNavHeading heading="Tomer Test Runner" headingHref={onSite("/")} />}
            startContent={
              <>
                <TopNavItem
                  label={shell.dashboard}
                  icon={!isTight && <Icon icon={LayoutDashboard} size="sm" />}
                  href={onSite("/")}
                  isSelected={pathname === "/"}
                />
                {PAGES.map(({ path, name, icon }) => (
                  <TopNavItem
                    key={path}
                    label={shell[name]}
                    icon={!isTight && <Icon icon={icon} size="sm" />}
                    href={onSite(path)}
                    isSelected={pathname.startsWith(path)}
                  />
                ))}
              </>
            }
            endContent={
              <>
                {!isNarrow && (
                  <>
                    <SiteSwitch width={136} />
                    <LanguageSwitch />
                  </>
                )}
                <ColorModeButton />
              </>
            }
          />
          {isNarrow && (
            <div className="site-row">
              <div className="site-row-switch">
                <SiteSwitch width="100%" />
              </div>
              <LanguageSwitch />
            </div>
          )}
        </>
      }
    >
      <div className="page">
        <Suspense fallback={<Skeleton height={320} />}>
          {/* Fades between pages. The key leaves out filters, which change without a fade. */}
          <ViewTransition key={pathname} default="none" enter="page-change" exit="page-change">
            <Outlet />
          </ViewTransition>
        </Suspense>
      </div>
    </AppShell>
  );
}
