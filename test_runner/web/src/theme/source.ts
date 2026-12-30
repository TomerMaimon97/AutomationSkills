import { defineTheme } from "@astryxdesign/core/theme";

// Warm paper, near-black ink and one tangerine signal, from Hallmark's Furrow theme.
export const furrow = defineTheme({
  name: "furrow",
  typography: {
    scale: { base: 15, ratio: 1.2 },
    body: { family: "Red Hat Text Variable", fallbacks: "ui-sans-serif, system-ui, sans-serif" },
    heading: {
      family: "Red Hat Display Variable",
      fallbacks: "ui-sans-serif, system-ui, sans-serif",
      weight: "semibold",
    },
    code: { family: "Red Hat Mono Variable", fallbacks: "ui-monospace, monospace" },
  },
  radius: { base: 3, multiplier: 1 },
  // A pair holds the light and the dark value.
  tokens: {
    "--color-accent": "oklch(70% 0.19 40)",
    "--color-on-accent": "oklch(18% 0.006 60)",
    "--color-text-accent": ["oklch(44% 0.14 40)", "oklch(85% 0.1 50)"],
    "--color-text-primary": ["oklch(20% 0.008 60)", "oklch(95% 0.006 85)"],
    "--color-text-secondary": ["oklch(42% 0.014 60)", "oklch(83% 0.01 75)"],
    "--color-background-body": ["oklch(94% 0.018 82)", "oklch(28% 0.009 60)"],
    "--color-background-surface": ["oklch(99% 0.006 85)", "oklch(33% 0.01 60)"],
    "--color-background-card": ["oklch(99% 0.006 85)", "oklch(33% 0.01 60)"],
    "--color-background-popover": ["oklch(99.5% 0.004 85)", "oklch(37% 0.011 60)"],
    "--color-background-muted": ["oklch(90% 0.02 82)", "oklch(40% 0.012 60)"],
    "--color-neutral": ["oklch(89% 0.022 82)", "oklch(41% 0.012 60)"],
    "--color-background-gray": ["oklch(89% 0.022 82)", "oklch(41% 0.012 60)"],
    "--color-overlay-hover": ["oklch(18% 0.006 60 / 0.04)", "oklch(93% 0.006 85 / 0.06)"],
    "--color-skeleton": ["oklch(90% 0.02 82)", "oklch(40% 0.012 60)"],
    "--color-track": ["oklch(83% 0.02 80)", "oklch(50% 0.012 60)"],
    "--color-border": ["oklch(83% 0.02 80)", "oklch(46% 0.012 60)"],
    "--color-border-control": ["oklch(54% 0.014 60)", "oklch(72% 0.01 60)"],
    "--focus-outline-color": ["oklch(55% 0.19 40)", "oklch(75% 0.17 45)"],
  },
});
