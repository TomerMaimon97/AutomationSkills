import { AppShell } from "@astryxdesign/core/AppShell";
import { useMediaQuery } from "@astryxdesign/core/hooks";
import { Icon } from "@astryxdesign/core/Icon";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { TopNav, TopNavHeading, TopNavItem } from "@astryxdesign/core/TopNav";
import {
  Bug,
  CirclePlay,
  ClipboardList,
  LayoutDashboard,
  ListChecks,
  Rocket,
  Waypoints,
} from "lucide-react";
import { Suspense, ViewTransition } from "react";
import { Outlet, useLocation } from "react-router";

import { SiteProvider, useSite } from "../api/site";
import { AssistantProvider } from "./Assistant";
import { ColorModeButton } from "./ColorModeButton";
import { SiteSwitch } from "./SiteSwitch";

const PAGES = [
  { path: "/cases", label: "Test cases", icon: ClipboardList },
  { path: "/plans", label: "Test plans", icon: ListChecks },
  { path: "/bugs", label: "Bugs", icon: Bug },
  { path: "/runs", label: "Test runs", icon: CirclePlay },
  { path: "/map", label: "Map", icon: Waypoints },
  { path: "/launcher", label: "Launcher", icon: Rocket },
];

/** Too narrow for the name, the pages and the switch in one row. */
const NARROW = "(width < 68rem)";

export function Shell() {
  return (
    <SiteProvider>
      <AssistantProvider>
        <Frame />
      </AssistantProvider>
    </SiteProvider>
  );
}

function Frame() {
  const { pathname } = useLocation();
  const { onSite } = useSite();
  const isNarrow = useMediaQuery(NARROW);
  return (
    <AppShell
      height="auto"
      variant="surface"
      mobileNav={{ breakpoint: "lg" }}
      topNav={
        <>
          <TopNav
            heading={<TopNavHeading heading="Tomer Test Runner" headingHref={onSite("/")} />}
            startContent={
              <>
                <TopNavItem
                  label="Dashboard"
                  icon={<Icon icon={LayoutDashboard} size="sm" />}
                  href={onSite("/")}
                  isSelected={pathname === "/"}
                />
                {PAGES.map(({ path, label, icon }) => (
                  <TopNavItem
                    key={path}
                    label={label}
                    icon={<Icon icon={icon} size="sm" />}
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
