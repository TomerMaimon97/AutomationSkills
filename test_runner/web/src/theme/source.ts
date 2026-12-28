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
    "--color-text-accent": ["oklch(45% 0.14 40)", "oklch(80% 0.12 45)"],
    "--color-text-primary": ["oklch(18% 0.006 60)", "oklch(93% 0.006 85)"],
    "--color-text-secondary": ["oklch(44% 0.012 60)", "oklch(74% 0.01 75)"],
    "--color-background-body": ["oklch(96% 0.011 85)", "oklch(17% 0.004 60)"],
    "--color-background-surface": ["oklch(99.5% 0.005 85)", "oklch(20.5% 0.004 60)"],
    "--color-background-card": ["oklch(99.5% 0.005 85)", "oklch(20.5% 0.004 60)"],
    "--color-background-popover": ["oklch(99.5% 0.005 85)", "oklch(25% 0.005 60)"],
    "--color-background-muted": ["oklch(92% 0.016 85)", "oklch(27% 0.006 60)"],
    "--color-neutral": ["oklch(92% 0.016 85)", "oklch(29% 0.006 60)"],
    "--color-background-gray": ["oklch(92% 0.016 85)", "oklch(29% 0.006 60)"],
    "--color-overlay-hover": ["oklch(18% 0.006 60 / 0.04)", "oklch(93% 0.006 85 / 0.06)"],
    "--color-skeleton": ["oklch(92% 0.016 85)", "oklch(27% 0.006 60)"],
    "--color-border": ["oklch(88% 0.013 85)", "oklch(32% 0.006 60)"],
    "--color-border-control": ["oklch(58% 0.012 60)", "oklch(62% 0.01 60)"],
    "--focus-outline-color": ["oklch(55% 0.19 40)", "oklch(75% 0.17 45)"],
  },
});
