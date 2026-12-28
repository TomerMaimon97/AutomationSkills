import { Icon } from "@astryxdesign/core/Icon";
import { IconButton } from "@astryxdesign/core/IconButton";
import { Moon, Sun } from "lucide-react";

import { useColorMode } from "../theme/ColorMode";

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
