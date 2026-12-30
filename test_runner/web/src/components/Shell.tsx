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
import { Suspense, ViewTransition } from "react";
import { Outlet, useLocation } from "react-router";

import { SiteProvider, useSite } from "../api/site";
import { DetectiveProvider } from "../detective/Detective";
import { ColorModeButton } from "./ColorModeButton";
import { SiteSwitch } from "./SiteSwitch";

const PAGES = [
  { path: "/about", label: "About", icon: UserRound },
  { path: "/cases", label: "Test cases", icon: ClipboardList },
  { path: "/plans", label: "Test plans", icon: ListChecks },
  { path: "/bugs", label: "Bugs", icon: Bug },
  { path: "/runs", label: "Test runs", icon: CirclePlay },
  { path: "/map", label: "Map", icon: Waypoints },
  { path: "/launcher", label: "Launcher", icon: Rocket },
  { path: "/integrations", label: "Integrations", icon: Blocks },
];

/** Too narrow for one row, so the switch gets its own. */
const NARROW = "(width < 80rem)";
/** Room for one row, but only without the icons of the pages. */
const TIGHT = "(width < 86rem)";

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
  const { onSite } = useSite();
  const isNarrow = useMediaQuery(NARROW);
  const isTight = useMediaQuery(TIGHT);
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
                  label="Dashboard"
                  icon={!isTight && <Icon icon={LayoutDashboard} size="sm" />}
                  href={onSite("/")}
                  isSelected={pathname === "/"}
                />
                {PAGES.map(({ path, label, icon }) => (
                  <TopNavItem
                    key={path}
                    label={label}
                    icon={!isTight && <Icon icon={icon} size="sm" />}
                    href={onSite(path)}
                    isSelected={pathname.startsWith(path)}
                  />
                ))}
              </>
            }
            endContent={
              <>
                {!isNarrow && <SiteSwitch width={136} />}
                <ColorModeButton />
              </>
            }
          />
          {isNarrow && (
            <div className="site-row">
              <SiteSwitch width="100%" />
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
