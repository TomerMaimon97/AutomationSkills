import { AppShell } from "@astryxdesign/core/AppShell";
import { Button } from "@astryxdesign/core/Button";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { TopNav, TopNavHeading, TopNavItem } from "@astryxdesign/core/TopNav";
import { Suspense } from "react";
import { Outlet, useLocation } from "react-router";

import { useSession } from "../api/session";
import { SiteProvider, useSite } from "../api/site";
import { AssistantProvider } from "./Assistant";
import { ColorModeButton } from "./ColorModeButton";
import { SiteSwitch } from "./SiteSwitch";

const PAGES = [
  { path: "/cases", label: "Test cases" },
  { path: "/bugs", label: "Bugs" },
  { path: "/runs", label: "Test runs" },
];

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
  return (
    <AppShell
      height="auto"
      variant="surface"
      topNav={
        <TopNav
          heading={<TopNavHeading heading="Tomer Test Runner" headingHref={onSite("/")} />}
          startContent={
            <>
              <TopNavItem label="Dashboard" href={onSite("/")} isSelected={pathname === "/"} />
              {PAGES.map(({ path, label }) => (
                <TopNavItem
                  key={path}
                  label={label}
                  href={onSite(path)}
                  isSelected={pathname.startsWith(path)}
                />
              ))}
            </>
          }
          endContent={
            <>
              <ColorModeButton />
              {isSignedIn ? (
                <Button label="Sign out" variant="ghost" clickAction={signOut} />
              ) : (
                <Button label="Sign in" variant="ghost" href="/sign-in" />
              )}
            </>
          }
        />
      }
    >
      <div className="page">
        <SiteSwitch />
        <Suspense fallback={<Skeleton height={320} />}>
          <Outlet />
        </Suspense>
      </div>
    </AppShell>
  );
}
