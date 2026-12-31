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

import type { Texts } from "../language/en";
import type { ToolId } from "./services";

/** What travels between two tools. */
export const KINDS = {
  bug: Bug,
  build: Workflow,
  call: Wrench,
  cases: ClipboardList,
  data: Database,
  email: Mail,
  error: TriangleAlert,
  event: CalendarDays,
  log: Terminal,
  message: MessageSquare,
  pull: GitPullRequest,
  report: ChartColumn,
  table: Sheet,
  work: SquareKanban,
} satisfies Record<keyof Texts["company"]["kinds"], LucideIcon>;

type Who = keyof Texts["company"]["who"];
type StoryTexts = Texts["company"]["stories"];

export interface Step {
  /** The name of its texts. */
  id: string;
  from: ToolId;
  to: ToolId;
  by: Who;
  kind: keyof typeof KINDS;
  /** People agree before this happens. */
  approvedBy?: Who;
}

export interface Story {
  id: keyof StoryTexts;
  steps: Step[];
}

/** What a step says. `title` and `lines` belong to what travels. */
export interface StepTexts {
  text: string;
  title: string;
  lines: string[];
  /** What the tool that is reached says about itself from now on. */
  mark: string;
}

export function stepTexts({ id }: Story, step: Step, { company }: Texts): StepTexts {
  // `story` checks that every step has its texts.
  return (company.stories[id].steps as Record<string, StepTexts>)[step.id] as StepTexts;
}

function story<Id extends keyof StoryTexts>(
  id: Id,
  steps: Record<keyof StoryTexts[Id]["steps"] & string, Omit<Step, "id">>,
): Story {
  return {
    id,
    steps: Object.entries<Omit<Step, "id">>(steps).map(([name, step]) => ({ id: name, ...step })),
  };
}

/** Made-up stories. Calls to Test Runner use tools that its MCP server in test_runner/mcp has. */
export const STORIES: Story[] = [
  story("bug", {
    nightly: { from: "jenkins", to: "playwright", by: "automatic", kind: "build" },
    testFails: { from: "playwright", to: "allure", by: "automatic", kind: "report" },
    uploaded: { from: "allure", to: "testRunner", by: "automatic", kind: "report" },
    asked: { from: "agent", to: "testRunner", by: "agent", kind: "call" },
    error: { from: "agent", to: "sentry", by: "agent", kind: "error" },
    drafted: { from: "agent", to: "jira", by: "agent", kind: "bug", approvedBy: "qa" },
    told: { from: "jira", to: "slack", by: "automatic", kind: "message" },
    fixed: { from: "jira", to: "github", by: "developer", kind: "pull" },
    tested: { from: "github", to: "jenkins", by: "automatic", kind: "build" },
    proven: { from: "agent", to: "jira", by: "agent", kind: "bug" },
    planned: { from: "agent", to: "tuskr", by: "agent", kind: "cases" },
  }),
  story("feature", {
    described: { from: "jira", to: "agent", by: "product", kind: "work" },
    casesDrafted: { from: "agent", to: "tuskr", by: "agent", kind: "cases", approvedBy: "qa" },
    apiTried: { from: "agent", to: "postman", by: "agent", kind: "log" },
    fieldsFound: { from: "agent", to: "playwright", by: "agent", kind: "call" },
    testsWritten: { from: "playwright", to: "github", by: "qa", kind: "pull" },
    allRun: { from: "github", to: "jenkins", by: "automatic", kind: "build" },
    kept: { from: "jenkins", to: "testRunner", by: "automatic", kind: "report" },
    marked: { from: "agent", to: "tuskr", by: "agent", kind: "cases" },
    ready: { from: "tuskr", to: "jira", by: "automatic", kind: "work" },
  }),
  story("release", {
    date: { from: "calendar", to: "tuskr", by: "qa", kind: "event" },
    started: { from: "tuskr", to: "jenkins", by: "qa", kind: "build" },
    watched: { from: "jenkins", to: "grafana", by: "automatic", kind: "report" },
    compared: { from: "jenkins", to: "sheets", by: "automatic", kind: "table" },
    checked: { from: "agent", to: "testRunner", by: "agent", kind: "call" },
    tables: { from: "jenkins", to: "supabase", by: "automatic", kind: "data", approvedBy: "qaAndProduct" },
    online: { from: "supabase", to: "vercel", by: "automatic", kind: "build" },
    firstHour: { from: "vercel", to: "sentry", by: "automatic", kind: "error" },
    stored: { from: "allure", to: "drive", by: "automatic", kind: "report" },
    mailed: { from: "drive", to: "gmail", by: "automatic", kind: "email" },
    told: { from: "vercel", to: "chat", by: "automatic", kind: "message" },
  }),
  story("production", {
    firstError: { from: "vercel", to: "sentry", by: "automatic", kind: "error" },
    onDuty: { from: "sentry", to: "slack", by: "automatic", kind: "message" },
    asked: { from: "slack", to: "agent", by: "qa", kind: "message" },
    logRead: { from: "agent", to: "vercel", by: "agent", kind: "log" },
    ordersRead: { from: "agent", to: "supabase", by: "agent", kind: "data" },
    drafted: { from: "agent", to: "jira", by: "agent", kind: "bug", approvedBy: "qa" },
    caseAdded: { from: "agent", to: "tuskr", by: "agent", kind: "cases", approvedBy: "qa" },
    fixed: { from: "jira", to: "github", by: "developer", kind: "pull" },
    tested: { from: "github", to: "jenkins", by: "automatic", kind: "build" },
    online: { from: "jenkins", to: "vercel", by: "automatic", kind: "build", approvedBy: "qa" },
    told: { from: "agent", to: "slack", by: "agent", kind: "message" },
  }),
];
