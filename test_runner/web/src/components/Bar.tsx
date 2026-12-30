import type { ReactNode } from "react";

import { useSeen } from "./useSeen";

/** A bar of shares, which grows once people can see it. The text beside it says the same. */
export function Bar({ children }: { children: ReactNode }) {
  const { ref, isSeen } = useSeen<HTMLDivElement>();
  return (
    <div ref={ref} className="bar" aria-hidden="true" data-seen={isSeen || undefined}>
      {children}
    </div>
  );
}
