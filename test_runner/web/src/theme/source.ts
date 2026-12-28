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
  tokens: {
    "--color-accent": "oklch(70% 0.19 40)",
    "--color-on-accent": "oklch(18% 0.006 60)",
    "--color-text-accent": "oklch(45% 0.14 40)",
    "--color-text-primary": "oklch(18% 0.006 60)",
    "--color-text-secondary": "oklch(44% 0.012 60)",
    "--color-background-body": "oklch(96% 0.011 85)",
    "--color-background-surface": "oklch(99.5% 0.005 85)",
    "--color-background-card": "oklch(99.5% 0.005 85)",
    "--color-background-popover": "oklch(99.5% 0.005 85)",
    "--color-background-muted": "oklch(92% 0.016 85)",
    "--color-neutral": "oklch(92% 0.016 85)",
    "--color-background-gray": "oklch(92% 0.016 85)",
    "--color-overlay-hover": "oklch(18% 0.006 60 / 0.04)",
    "--color-skeleton": "oklch(92% 0.016 85)",
    "--color-border": "oklch(88% 0.013 85)",
    "--color-border-control": "oklch(58% 0.012 60)",
    "--focus-outline-color": "oklch(55% 0.19 40)",
  },
});
