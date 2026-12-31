import { counted } from "./common";

export const runs = {
  title: "Test runs",
  intro: "What happened each time the automated tests ran.",
  all: "All test runs",
  environment: "Environment",
  notLoaded: "The runs could not be loaded",
  oneNotLoaded: "This run could not be loaded",
  counted: (number: number) => counted(number, "run"),
  nothingMatches: "Nothing matches",
  tryOther: "Try fewer filters.",
  noneYet: "No runs yet",
  appearHere: "They appear here once the results of a test run are uploaded.",
  started: "Started",
  site: "Site",
  results: "Results",
  time: "Time",
  version: "Version",
  notRecorded: "Not recorded",
  withChanges: (commit: string) => `${commit} with changes`,
  /** A site and its environment, such as "Toolshop on preprod". */
  target: (site: string, environment: string) => `${site} on ${environment}`,
  /** Several tests with the same result. */
  ended: {
    failed: (number: number) => `${number} failed`,
    broken: (number: number) => `${number} broken`,
    known_defect: (number: number) => `${number} known defect`,
    skipped: (number: number) => `${number} skipped`,
    passed: (number: number) => `${number} passed`,
  },
  passed: (rate: number) => `${rate}% passed`,
  passedSame: (rate: number) => `${rate}% passed, the same as the run before`,
  passedChanged: (rate: number, change: number) =>
    `${rate}% passed, ${change > 0 ? "up" : "down"} ${counted(Math.abs(change), "point")} since the run before`,
  passedOf: (passed: number, all: number) => `${passed} of ${counted(all, "test")} passed`,
  showResults: "Show results",
  allResults: (number: number) => `All ${number}`,
  askAi: "Ask AI",
  askAiAbout: (test: string) => `Ask AI about ${test}`,
  chart: {
    title: "Results over time",
    intro: (most: number) =>
      `Each column is a run, and its height is the number of tests. The tallest had ${counted(most, "test")}. Choose a result to hide or show it.`,
    failedOrBroken: "Failed or broken",
    noResults: "no results",
  },
};
