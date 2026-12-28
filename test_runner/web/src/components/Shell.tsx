import { AppShell } from "@astryxdesign/core/AppShell";
import { Button } from "@astryxdesign/core/Button";
import { useMediaQuery } from "@astryxdesign/core/hooks";
import { Icon } from "@astryxdesign/core/Icon";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { TopNav, TopNavHeading, TopNavItem } from "@astryxdesign/core/TopNav";
import { Bug, CirclePlay, ClipboardList, LayoutDashboard, Waypoints } from "lucide-react";
import { Suspense, ViewTransition } from "react";
import { Outlet, useLocation } from "react-router";

import { useSession } from "../api/session";
import { SiteProvider, useSite } from "../api/site";
import { AssistantProvider } from "./Assistant";
import { ColorModeButton } from "./ColorModeButton";
import { SiteSwitch } from "./SiteSwitch";

const PAGES = [
  { path: "/cases", label: "Test cases", icon: ClipboardList },
  { path: "/bugs", label: "Bugs", icon: Bug },
  { path: "/runs", label: "Test runs", icon: CirclePlay },
  { path: "/map", label: "Map", icon: Waypoints },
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
  const { isSignedIn, signOut } = useSession();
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
                {isSignedIn ? (
                  <Button label="Sign out" variant="ghost" clickAction={signOut} />
                ) : (
                  <Button label="Sign in" variant="ghost" href="/sign-in" />
                )}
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
