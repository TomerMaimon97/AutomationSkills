import { AppShell } from "@astryxdesign/core/AppShell";
import { Button } from "@astryxdesign/core/Button";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { TopNav, TopNavHeading, TopNavItem } from "@astryxdesign/core/TopNav";
import { Suspense } from "react";
import { Outlet, useLocation } from "react-router";

import { useSession } from "../api/session";
import { AssistantProvider } from "./Assistant";

export function Shell() {
  const { pathname } = useLocation();
  const { isSignedIn, signOut } = useSession();
  return (
    <AssistantProvider>
    <AppShell
      height="auto"
      variant="surface"
      topNav={
        <TopNav
          heading={<TopNavHeading heading="Test Runner" headingHref="/" />}
          startContent={
            <>
              <TopNavItem
                label="Test cases"
                href="/cases"
                isSelected={pathname.startsWith("/cases")}
              />
              <TopNavItem label="Bugs" href="/bugs" isSelected={pathname.startsWith("/bugs")} />
              <TopNavItem
                label="Test runs"
                href="/runs"
                isSelected={pathname.startsWith("/runs")}
              />
            </>
          }
          endContent={
            isSignedIn ? (
              <Button label="Sign out" variant="ghost" clickAction={signOut} />
            ) : (
              <Button label="Sign in" variant="ghost" href="/sign-in" />
            )
          }
        />
      }
    >
      <div className="page">
        <Suspense fallback={<Skeleton height={320} />}>
          <Outlet />
        </Suspense>
      </div>
    </AppShell>
    </AssistantProvider>
  );
}
