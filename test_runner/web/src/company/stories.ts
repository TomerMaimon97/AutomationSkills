import {
  Bug,
  CalendarDays,
  ChartColumn,
  ClipboardList,
  Database,
  GitPullRequest,
  Mail,
  MessageSquare,
  Sheet,
  SquareKanban,
  Terminal,
  TriangleAlert,
  Workflow,
  Wrench,
  type LucideIcon,
} from "lucide-react";

import type { ToolId } from "./services";

/** What travels between two tools. */
export const KINDS = {
  bug: { icon: Bug, name: "Bug report" },
  build: { icon: Workflow, name: "Build" },
  call: { icon: Wrench, name: "MCP call" },
  cases: { icon: ClipboardList, name: "Test cases" },
  data: { icon: Database, name: "Data" },
  email: { icon: Mail, name: "Email" },
  error: { icon: TriangleAlert, name: "Error" },
  event: { icon: CalendarDays, name: "Event" },
  log: { icon: Terminal, name: "Log" },
  message: { icon: MessageSquare, name: "Message" },
  pull: { icon: GitPullRequest, name: "Pull request" },
  report: { icon: ChartColumn, name: "Report" },
  table: { icon: Sheet, name: "Table" },
  work: { icon: SquareKanban, name: "Work item" },
} satisfies Record<string, { icon: LucideIcon; name: string }>;

export type Who = "AI agent" | "Automatic" | "Developer" | "Product" | "QA";

export interface Step {
  from: ToolId;
  to: ToolId;
  by: Who;
  text: string;
  /** People agree before this happens. */
  approvedBy?: string;
  item: { kind: keyof typeof KINDS; title: string; lines: string[] };
  /** What the tool that is reached says about itself from now on. */
  mark: string;
}

export interface Story {
  id: string;
  name: string;
  intro: string;
  steps: Step[];
}

/** Made-up stories. Calls to Test Runner use tools that its MCP server in test_runner/mcp has. */
export const STORIES: Story[] = [
  {
    id: "bug",
    name: "A bug is found",
    intro: "A test fails at night. By the afternoon the bug is fixed and closed.",
    steps: [
      {
        from: "jenkins",
        to: "playwright",
        by: "Automatic",
        text: "At two in the morning Jenkins starts the nightly run.",
        item: {
          kind: "build",
          title: "Nightly build 318",
          lines: ["412 tests on staging", "Started by the schedule"],
        },
        mark: "412 tests running",
      },
      {
        from: "playwright",
        to: "allure",
        by: "Automatic",
        text: "One test fails. The report keeps each of its steps.",
        item: {
          kind: "report",
          title: "TC-0125 failed",
          lines: ["Confirm an order twice", "Expected 1 invoice, found 2"],
        },
        mark: "1 of 412 failed",
      },
      {
        from: "allure",
        to: "testRunner",
        by: "Automatic",
        text: "The results are uploaded, so that they can be compared with earlier runs.",
        item: { kind: "report", title: "Run 42", lines: ["411 passed, 1 failed", "Run 41 had no failures"] },
        mark: "Run 42 saved",
      },
      {
        from: "agent",
        to: "testRunner",
        by: "AI agent",
        text: "The agent asks what is known about the failure.",
        item: {
          kind: "call",
          title: 'analyse_failure(run_id: 42, case_id: "TC-0125")',
          lines: ["Passed in run 41", "No bug is recorded yet"],
        },
        mark: "Failure is new",
      },
      {
        from: "agent",
        to: "sentry",
        by: "AI agent",
        text: "It looks for the error that the application had at that moment.",
        item: {
          kind: "error",
          title: "Two invoices for one cart",
          lines: ["Checkout, confirm order", "Two requests within 140 ms"],
        },
        mark: "Cause found",
      },
      {
        from: "agent",
        to: "jira",
        by: "AI agent",
        approvedBy: "QA",
        text: "The agent drafts the bug report. A tester checks it before it is filed.",
        item: {
          kind: "bug",
          title: "TS-214: Confirming twice creates two invoices",
          lines: ["High, checkout page", "Found by TC-0125 in build 318", "Steps, error and report attached"],
        },
        mark: "TS-214 open",
      },
      {
        from: "jira",
        to: "slack",
        by: "Automatic",
        text: "The team that owns the checkout hears about it at once.",
        item: {
          kind: "message",
          title: "#checkout",
          lines: ["TS-214 is new and high: confirming twice creates two invoices."],
        },
        mark: "#checkout told",
      },
      {
        from: "jira",
        to: "github",
        by: "Developer",
        text: "A developer takes the bug and opens the fix.",
        item: {
          kind: "pull",
          title: "#1093 Ignore a second confirmation",
          lines: ["Fixes TS-214", "Reviewed by one developer"],
        },
        mark: "Fix in review",
      },
      {
        from: "github",
        to: "jenkins",
        by: "Automatic",
        text: "The fix is tested before it may be merged.",
        item: { kind: "build", title: "Build 319", lines: ["412 of 412 tests passed", "TC-0125 passes again"] },
        mark: "Build 319 passed",
      },
      {
        from: "agent",
        to: "jira",
        by: "AI agent",
        text: "The agent adds the proof to the bug and closes it.",
        item: { kind: "bug", title: "TS-214 is done", lines: ["Fixed by #1093", "Proven by build 319"] },
        mark: "TS-214 done",
      },
      {
        from: "agent",
        to: "tuskr",
        by: "AI agent",
        text: "The result goes back to the test plan, where the next cycle starts.",
        item: { kind: "cases", title: "TC-0125 passed", lines: ["Nightly cycle, 412 of 412", "Linked to TS-214"] },
        mark: "Cycle complete",
      },
    ],
  },
  {
    id: "feature",
    name: "A new feature",
    intro: "Tests are planned with the feature, not after it.",
    steps: [
      {
        from: "jira",
        to: "agent",
        by: "Product",
        text: "Product describes the feature. The agent reads what it must do.",
        item: {
          kind: "work",
          title: "TS-230: Pay with a gift card",
          lines: ["A card pays all or part of an order", "An empty card is refused"],
        },
        mark: "Reading TS-230",
      },
      {
        from: "agent",
        to: "tuskr",
        by: "AI agent",
        approvedBy: "QA",
        text: "It drafts test cases. A tester removes one and adds two.",
        item: {
          kind: "cases",
          title: "7 cases for gift cards",
          lines: ["Pays in full, pays in part", "Empty, expired and unknown cards"],
        },
        mark: "7 cases planned",
      },
      {
        from: "agent",
        to: "postman",
        by: "AI agent",
        text: "The API is ready before the page is, so it is tried first.",
        item: {
          kind: "log",
          title: "POST /gift-cards/check",
          lines: ["Valid card: 200", "Unknown card: 404", "Expired card: 422"],
        },
        mark: "3 requests tried",
      },
      {
        from: "agent",
        to: "playwright",
        by: "AI agent",
        text: "On the new page the agent finds the fields that a test needs.",
        item: {
          kind: "call",
          title: "Read the checkout page",
          lines: ['Text field "Gift card number"', 'Button "Use gift card"'],
        },
        mark: "Locators found",
      },
      {
        from: "playwright",
        to: "github",
        by: "QA",
        text: "A tester finishes the tests and asks for a review.",
        item: {
          kind: "pull",
          title: "#1101 Test paying with a gift card",
          lines: ["7 new tests", "Reviewed by a developer and a tester"],
        },
        mark: "#1101 in review",
      },
      {
        from: "github",
        to: "jenkins",
        by: "Automatic",
        text: "The new tests run with all the others.",
        item: { kind: "build", title: "Build 322", lines: ["419 of 419 tests passed", "7 of them are new"] },
        mark: "Build 322 passed",
      },
      {
        from: "jenkins",
        to: "testRunner",
        by: "Automatic",
        text: "The run is kept with the history of the site.",
        item: { kind: "report", title: "Run 45", lines: ["419 passed", "Gift cards tested for the first time"] },
        mark: "Run 45 saved",
      },
      {
        from: "agent",
        to: "tuskr",
        by: "AI agent",
        text: "The agent marks the cases as automated.",
        item: { kind: "cases", title: "7 of 7 cases automated", lines: ["Gift cards", "Nothing left to test by hand"] },
        mark: "7 automated",
      },
      {
        from: "tuskr",
        to: "jira",
        by: "Automatic",
        text: "Product sees that the feature is tested and ready.",
        item: { kind: "work", title: "TS-230 is ready", lines: ["7 of 7 cases passed", "Waiting for the next release"] },
        mark: "TS-230 ready",
      },
    ],
  },
  {
    id: "release",
    name: "A release",
    intro: "Everything is tested once more, and people decide.",
    steps: [
      {
        from: "calendar",
        to: "tuskr",
        by: "QA",
        text: "The release date opens a test cycle.",
        item: { kind: "event", title: "Release 4.2", lines: ["Thursday at 10:00", "Testing starts on Tuesday"] },
        mark: "Cycle 4.2 open",
      },
      {
        from: "tuskr",
        to: "jenkins",
        by: "QA",
        text: "A tester starts every test in the plan.",
        item: { kind: "build", title: "Release build 330", lines: ["419 tests", "API, browser and load"] },
        mark: "Build 330 running",
      },
      {
        from: "jenkins",
        to: "grafana",
        by: "Automatic",
        text: "During the load test, the servers are watched too.",
        item: {
          kind: "report",
          title: "Load test, 500 users",
          lines: ["95% of the answers within 420 ms", "Processor at 61%"],
        },
        mark: "Servers cope",
      },
      {
        from: "jenkins",
        to: "sheets",
        by: "Automatic",
        text: "The figures join those of earlier releases.",
        item: { kind: "table", title: "Releases compared", lines: ["4.1: 398 tests, 455 ms", "4.2: 419 tests, 420 ms"] },
        mark: "4.2 added",
      },
      {
        from: "agent",
        to: "testRunner",
        by: "AI agent",
        text: "The agent checks whether anything is worse than before.",
        item: { kind: "call", title: "compare_runs(run_id: 47)", lines: ["No new failures", "One known defect, low"] },
        mark: "Nothing worse",
      },
      {
        from: "jenkins",
        to: "supabase",
        by: "Automatic",
        approvedBy: "QA and Product",
        text: "People read the results and say yes. Then the database is updated.",
        item: { kind: "data", title: "Update the tables", lines: ["Adds a table for gift cards", "A backup was made first"] },
        mark: "Tables updated",
      },
      {
        from: "supabase",
        to: "vercel",
        by: "Automatic",
        text: "With the tables in place, the website goes live.",
        item: { kind: "build", title: "Release 4.2 is online", lines: ["Smoke test: 12 of 12 passed", "4.1 is kept to go back to"] },
        mark: "4.2 online",
      },
      {
        from: "vercel",
        to: "sentry",
        by: "Automatic",
        text: "The first hour is watched for new errors.",
        item: { kind: "error", title: "No new errors", lines: ["First hour of 4.2", "2,140 visits"] },
        mark: "No new errors",
      },
      {
        from: "allure",
        to: "drive",
        by: "Automatic",
        text: "The full report is stored for later questions.",
        item: { kind: "report", title: "Release 4.2, test report", lines: ["419 tests with their steps", "In the folder Releases"] },
        mark: "Report stored",
      },
      {
        from: "drive",
        to: "gmail",
        by: "Automatic",
        text: "Managers get a summary with a link to the report.",
        item: { kind: "email", title: "Release 4.2 is tested and online", lines: ["To: everyone in the release", "418 passed, 1 known defect"] },
        mark: "Summary sent",
      },
      {
        from: "vercel",
        to: "chat",
        by: "Automatic",
        text: "The team hears that the work is done.",
        item: { kind: "message", title: "Release room", lines: ["4.2 is online. Thank you, everyone."] },
        mark: "Team told",
      },
    ],
  },
  {
    id: "production",
    name: "A bug in production",
    intro: "Customers meet a bug first. It is fixed, and gets the test that was missing.",
    steps: [
      {
        from: "vercel",
        to: "sentry",
        by: "Automatic",
        text: "The live website reports an error that nobody has seen before.",
        item: { kind: "error", title: "Payment without an invoice", lines: ["37 times in 10 minutes", "Only with gift cards"] },
        mark: "37 errors",
      },
      {
        from: "sentry",
        to: "slack",
        by: "Automatic",
        text: "The people on duty are told within a minute.",
        item: { kind: "message", title: "#on-duty", lines: ["New error in 4.2: payment without an invoice, 37 times."] },
        mark: "On duty told",
      },
      {
        from: "slack",
        to: "agent",
        by: "QA",
        text: "A tester asks the agent in the same conversation.",
        item: { kind: "message", title: "#on-duty", lines: ["What do these 37 payments have in common?"] },
        mark: "Looking for the cause",
      },
      {
        from: "agent",
        to: "vercel",
        by: "AI agent",
        text: "It reads the log of the website.",
        item: { kind: "log", title: "Log of the checkout", lines: ["The gift card paid the full amount", "Then: amount must be above 0"] },
        mark: "Log read",
      },
      {
        from: "agent",
        to: "supabase",
        by: "AI agent",
        text: "Then it checks which orders were stored. It can read, but not change them.",
        item: { kind: "data", title: "Orders without an invoice", lines: ["37 orders", "All were paid in full by gift card"] },
        mark: "37 orders found",
      },
      {
        from: "agent",
        to: "jira",
        by: "AI agent",
        approvedBy: "QA",
        text: "The bug report holds the cause and the customers it affects.",
        item: {
          kind: "bug",
          title: "TS-241: No invoice when a gift card pays everything",
          lines: ["Critical, checkout page", "37 customers affected", "Error, log and orders attached"],
        },
        mark: "TS-241 open",
      },
      {
        from: "agent",
        to: "tuskr",
        by: "AI agent",
        approvedBy: "QA",
        text: "No test checked the invoice, so the missing case is added.",
        item: { kind: "cases", title: "TC-0420: A full gift card payment has an invoice", lines: ["Critical, API test", "Linked to TS-241"] },
        mark: "TC-0420 added",
      },
      {
        from: "jira",
        to: "github",
        by: "Developer",
        text: "The fix and its new test arrive together.",
        item: { kind: "pull", title: "#1118 Make an invoice for 0", lines: ["Fixes TS-241", "Adds the test for TC-0420"] },
        mark: "Fix in review",
      },
      {
        from: "github",
        to: "jenkins",
        by: "Automatic",
        text: "The new test fails without the fix, and passes with it.",
        item: { kind: "build", title: "Build 341", lines: ["420 of 420 tests passed", "TC-0420 passes"] },
        mark: "Build 341 passed",
      },
      {
        from: "jenkins",
        to: "vercel",
        by: "Automatic",
        approvedBy: "QA",
        text: "The fix goes online on the same day.",
        item: { kind: "build", title: "Release 4.2.1 is online", lines: ["Smoke test: 12 of 12 passed", "No new errors"] },
        mark: "4.2.1 online",
      },
      {
        from: "agent",
        to: "slack",
        by: "AI agent",
        text: "The conversation ends where it began, with the full story.",
        item: { kind: "message", title: "#on-duty", lines: ["TS-241 is fixed in 4.2.1.", "37 invoices still have to be sent."] },
        mark: "Story told",
      },
    ],
  },
];
