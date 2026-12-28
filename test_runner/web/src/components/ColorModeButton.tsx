import { Icon } from "@astryxdesign/core/Icon";
import { IconButton } from "@astryxdesign/core/IconButton";
import type { SVGProps } from "react";

import { useColorMode } from "../theme/ColorMode";

const LINES = { fill: "none", stroke: "currentColor", strokeWidth: 1.5, strokeLinecap: "round" } as const;

function Moon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 24 24" {...LINES} strokeLinejoin="round" {...props}>
      <path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5Z" />
    </svg>
  );
}

function Sun(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 24 24" {...LINES} {...props}>
      <circle cx="12" cy="12" r="4" />
      <path d="M12 3v2m0 14v2M3 12h2m14 0h2M5.6 5.6 7 7m10 10 1.4 1.4M5.6 18.4 7 17M17 7l1.4-1.4" />
    </svg>
  );
}

export function ColorModeButton() {
  const { isDark, toggle } = useColorMode();
  const label = isDark ? "Use light colours" : "Use dark colours";
  return (
    <IconButton
      variant="ghost"
      label={label}
      tooltip={label}
      icon={<Icon icon={isDark ? Sun : Moon} />}
      onClick={toggle}
    />
  );
}
