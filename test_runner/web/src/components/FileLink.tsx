import type { ComponentProps } from "react";

/** A file to download, which the router would take for a page of the website. */
export function FileLink(props: ComponentProps<"a">) {
  return <a {...props} download />;
}
