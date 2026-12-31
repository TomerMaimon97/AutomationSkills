import { defineTheme } from "@astryxdesign/core/theme";

// Cool slate, near-black ink and one tangerine signal. The type and shapes are from Hallmark's Furrow theme.
export const furrow = defineTheme({
  name: "furrow",
  typography: {
    scale: { base: 15, ratio: 1.2 },
    // Red Hat has no Hebrew letters, so Heebo draws those.
    body: { family: "Red Hat Text Variable", fallbacks: "'Heebo Variable', ui-sans-serif, system-ui, sans-serif" },
    heading: {
      family: "Red Hat Display Variable",
      fallbacks: "'Heebo Variable', ui-sans-serif, system-ui, sans-serif",
      weight: "semibold",
    },
    code: { family: "Red Hat Mono Variable", fallbacks: "'Heebo Variable', ui-monospace, monospace" },
  },
  radius: { base: 3, multiplier: 1 },
  // A pair holds the light and the dark value.
  tokens: {
    "--color-accent": "oklch(70% 0.19 40)",
    "--color-on-accent": "oklch(18% 0.012 255)",
    "--color-text-accent": ["oklch(44% 0.14 40)", "oklch(85% 0.1 50)"],
    "--color-text-primary": ["oklch(21% 0.02 255)", "oklch(95% 0.005 250)"],
    "--color-text-secondary": ["oklch(41% 0.022 255)", "oklch(81% 0.014 250)"],
    "--color-background-body": ["oklch(90% 0.009 255)", "oklch(27% 0.014 255)"],
    "--color-background-surface": ["oklch(97.5% 0.004 250)", "oklch(32% 0.016 255)"],
    "--color-background-card": ["oklch(97.5% 0.004 250)", "oklch(32% 0.016 255)"],
    "--color-background-popover": ["oklch(98.5% 0.003 250)", "oklch(36.5% 0.018 255)"],
    "--color-background-muted": ["oklch(87.5% 0.011 255)", "oklch(39% 0.019 255)"],
    "--color-neutral": ["oklch(85% 0.013 255)", "oklch(40.5% 0.02 255)"],
    "--color-background-gray": ["oklch(85% 0.013 255)", "oklch(40.5% 0.02 255)"],
    "--color-overlay-hover": ["oklch(21% 0.02 255 / 0.05)", "oklch(95% 0.005 250 / 0.07)"],
    "--color-skeleton": ["oklch(87.5% 0.011 255)", "oklch(39% 0.019 255)"],
    "--color-track": ["oklch(80% 0.015 255)", "oklch(50% 0.02 255)"],
    "--color-border": ["oklch(81.5% 0.013 255)", "oklch(44.5% 0.02 255)"],
    "--color-border-control": ["oklch(52% 0.022 255)", "oklch(71% 0.018 250)"],
    "--focus-outline-color": ["oklch(55% 0.19 40)", "oklch(75% 0.17 45)"],
  },
});
