import { Icon } from "@astryxdesign/core/Icon";
import { IconButton } from "@astryxdesign/core/IconButton";
import { Moon, Sun } from "lucide-react";

import { useLanguage } from "../language/Language";
import { useColorMode } from "../theme/ColorMode";

export function ColorModeButton() {
  const { isDark, toggle } = useColorMode();
  const { shell } = useLanguage().texts;
  const label = isDark ? shell.useLight : shell.useDark;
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
