/** Turn 1 and "bug" into "1 bug", and 2 into "2 bugs". */
export function counted(number: number, one: string): string {
  return `${number} ${one}${number === 1 ? "" : "s"}`;
}

export const actions = {
  tryAgain: "Try again",
  clearFilters: "Clear filters",
  save: "Save",
  cancel: "Cancel",
  remove: "Remove",
};

export const common = {
  all: "All",
  none: "None",
  demo: "Demo",
  busy: "Busy",
  steps: "Steps",
  usedHere: "Used here",
  example: "Example",
  sectionsOfThisPage: "Sections of this page",
  noCasesOnSite: "This site has no test cases yet.",
  /** A map or a flow to move around in. */
  drawing: {
    controls: "Zoom",
    zoomIn: "Zoom in",
    zoomOut: "Zoom out",
    showAll: "Show everything",
    line: (from: string, to: string) => `Line from ${from} to ${to}`,
  },
};

export const counts = {
  bugs: (number: number) => counted(number, "bug"),
  cases: (number: number) => counted(number, "case"),
  testCases: (number: number) => counted(number, "test case"),
  tests: (number: number) => counted(number, "test"),
  pages: (number: number) => counted(number, "page"),
  minutes: (number: number) => counted(number, "minute"),
  months: (number: number) => counted(number, "month"),
};

export const units = {
  seconds: (seconds: string) => `${seconds} s`,
  minutesAndSeconds: (minutes: number, seconds: number) => `${minutes} min ${seconds} s`,
  milliseconds: (milliseconds: string) => `${milliseconds} ms`,
  hours: (hours: string) => `${hours} ${hours === "1" ? "hour" : "hours"}`,
};

/** Fixed values of the records and runs. One without a text here is shown as it is stored. */
export const values = {
  draft: "Draft",
  ready: "Ready",
  low: "Low",
  medium: "Medium",
  high: "High",
  critical: "Critical",
  unrated: "Unrated",
  none: "None",
  planned: "Planned",
  not_worth_it: "Not worth it",
  automated: "Automated",
  not_automated: "Not automated",
  open: "Open",
  in_progress: "In progress",
  fixed: "Fixed",
  wont_fix: "Won't fix",
  api: "API",
  contract: "Contract",
  ui: "UI",
  e2e: "End-to-end",
  accessibility: "Accessibility",
  load: "Load",
  database: "Database",
  infrastructure: "Infrastructure",
  unknown: "Not known",
  failed: "Failed",
  broken: "Broken",
  known_defect: "Known defect",
  skipped: "Skipped",
  passed: "Passed",
  owner: "Owner",
  visitor: "Visitor",
  import: "Import",
};

/** Answers of the server that another language translates, by their English text. */
const server: Record<string, string> = {};

export const errors = {
  server,
  offline: "The server cannot be reached. Check your connection and try again.",
  serverProblem: "The server had a problem. Try again in a minute.",
  invalid: "Some of this data is not valid.",
  conflict: "This was changed after you opened it. Reload it and try again.",
  notFound: "There is nothing with this ID.",
  storage: "Your browser could not save this. Its storage is full or blocked for this website.",
  logo: "The logo could not be loaded. Try again.",
  report: "Allure's report could not be loaded. Try again.",
  fields: {
    needed: "this is needed",
    tooLong: (most: number) => `use at most ${most} characters`,
    tooMany: (most: number) => `use at most ${most}`,
    control: "control characters are not allowed",
    page: "use lower-case letters, digits and hyphens, such as home",
    tags: "use lower-case letters, digits and hyphens, such as smoke",
    requirements: "use IDs such as HOME-01",
    test_cases: "use IDs such as TC-0001",
  },
};
