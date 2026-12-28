import { Theme, type ThemeMode } from "@astryxdesign/core/theme";
import { createContext, useContext, useState, useSyncExternalStore, type ReactNode } from "react";

import { furrowTheme } from "./furrow.js";

const KEY = "color-mode";
const DARK = window.matchMedia("(prefers-color-scheme: dark)");

const ColorModeContext = createContext({ isDark: false, toggle: () => {} });

/** The visitor's own choice, or else what their computer uses. */
function chosen(): ThemeMode {
  try {
    const mode = localStorage.getItem(KEY);
    return mode === "dark" || mode === "light" ? mode : "system";
  } catch {
    return "system"; // The browser blocks storage.
  }
}

function keep(mode: ThemeMode) {
  try {
    localStorage.setItem(KEY, mode);
  } catch {
    // The choice then lasts until the page is closed.
  }
}

function onSystemChange(notify: () => void) {
  DARK.addEventListener("change", notify);
  return () => DARK.removeEventListener("change", notify);
}

/** Shows the website in light or dark colours. */
export function ColorModeProvider({ children }: { children: ReactNode }) {
  const [mode, setMode] = useState(chosen);
  const isSystemDark = useSyncExternalStore(onSystemChange, () => DARK.matches);
  const isDark = mode === "system" ? isSystemDark : mode === "dark";
  const toggle = () => {
    const next = isDark ? "light" : "dark";
    keep(next);
    setMode(next);
  };
  return (
    <ColorModeContext value={{ isDark, toggle }}>
      <Theme theme={furrowTheme} mode={mode}>
        {children}
      </Theme>
    </ColorModeContext>
  );
}

export function useColorMode() {
  return useContext(ColorModeContext);
}
