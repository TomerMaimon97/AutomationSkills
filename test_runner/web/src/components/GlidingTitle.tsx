import { ViewTransition, type ReactNode } from "react";

/** The title of a record, which glides from its place in a list to the top of its page. */
export function GlidingTitle({ id, children }: { id: string; children: ReactNode }) {
  return (
    <ViewTransition name={`title-${id}`} default="none" share="title-glide">
      {children}
    </ViewTransition>
  );
}
