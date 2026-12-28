import type { ComponentProps } from "react";
import { Link } from "react-router";

/** Lets Astryx links change the page without loading the site again. */
export function RouterLink({ href, ...rest }: ComponentProps<"a">) {
  return <Link to={href ?? "/"} {...rest} />;
}
