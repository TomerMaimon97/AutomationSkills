import {
  Activity,
  AppWindow,
  Bot,
  CalendarDays,
  ChartColumn,
  CirclePlay,
  ClipboardCheck,
  CloudUpload,
  Database,
  Gauge,
  GitPullRequest,
  HardDrive,
  Mail,
  MessageSquare,
  MessagesSquare,
  Send,
  Sheet,
  SquareKanban,
  Workflow,
  type LucideIcon,
} from "lucide-react";

export const STAGES = ["Test", "Run", "Report", "Track", "Fix", "Release"] as const;
export type Stage = (typeof STAGES)[number];

export interface Service {
  icon: LucideIcon;
  name: string;
  text: string;
  /** What it does, in two or three words for the map. */
  role: string;
  /** This project really uses the service, though not through MCP. */
  isUsed: boolean;
  /** The part of the work it belongs to. Without one, only the map shows it. */
  stage?: Stage;
  server?: string;
  href?: string;
}

export type ToolId =
  | "agent"
  | "allure"
  | "calendar"
  | "chat"
  | "drive"
  | "github"
  | "gmail"
  | "grafana"
  | "jenkins"
  | "jira"
  | "playwright"
  | "postman"
  | "sentry"
  | "sheets"
  | "slack"
  | "supabase"
  | "testRunner"
  | "tuskr"
  | "vercel";

/** In the order of the list. Each official MCP server is linked, and for Tuskr a community one. */
export const SERVICES: Record<ToolId, Service> = {
  playwright: {
    icon: AppWindow,
    name: "Playwright",
    text: "Opens a page in a browser, tries it, and finds the locators for a new test.",
    role: "Browser tests",
    isUsed: true,
    stage: "Test",
    server: "Playwright MCP",
    href: "https://github.com/microsoft/playwright-mcp",
  },
  postman: {
    icon: Send,
    name: "Postman",
    text: "Keeps the API requests of the team, and tries them before they become tests.",
    role: "API requests",
    isUsed: false,
    stage: "Test",
    server: "Postman MCP",
    href: "https://github.com/postmanlabs/postman-mcp-server",
  },
  jenkins: {
    icon: Workflow,
    name: "Jenkins",
    text: "Starts the tests after a change or every night, and keeps the log of each build.",
    role: "Pipelines",
    isUsed: false,
    stage: "Run",
    server: "Jenkins MCP plugin",
    href: "https://plugins.jenkins.io/mcp-server/",
  },
  grafana: {
    icon: Gauge,
    name: "Grafana",
    text: "Shows how the servers cope during a load test, and warns when they slow down.",
    role: "Server load",
    isUsed: false,
    stage: "Run",
    server: "Grafana MCP",
    href: "https://github.com/grafana/mcp-grafana",
  },
  gmail: {
    icon: Mail,
    name: "Gmail",
    text: "Emails the summary of a run to the people who need it.",
    role: "Emails",
    isUsed: false,
    stage: "Report",
    server: "Gmail MCP",
    href: "https://developers.google.com/workspace/gmail/api/guides/configure-mcp-server",
  },
  chat: {
    icon: MessagesSquare,
    name: "Google Chat",
    text: "Posts the results of a run in the space of the team.",
    role: "Team space",
    isUsed: false,
    stage: "Report",
    server: "Google Chat MCP",
    href: "https://developers.google.com/workspace/chat/api/guides/configure-mcp-server",
  },
  slack: {
    icon: MessageSquare,
    name: "Slack",
    text: "Tells the team which tests failed, and finds what was already said about them.",
    role: "Team messages",
    isUsed: false,
    stage: "Report",
    server: "Slack MCP",
    href: "https://docs.slack.dev/ai/slack-mcp-server/",
  },
  sheets: {
    icon: Sheet,
    name: "Google Sheets",
    text: "Holds test data, and collects results to compare them over time.",
    role: "Comparisons",
    isUsed: false,
    stage: "Report",
    server: "Google Sheets MCP",
    href: "https://developers.google.com/workspace/sheets/api/guides/configure-mcp-server",
  },
  drive: {
    icon: HardDrive,
    name: "Google Drive",
    text: "Stores the reports of earlier runs, and finds them again.",
    role: "Stored reports",
    isUsed: false,
    stage: "Report",
    server: "Google Drive MCP",
    href: "https://developers.google.com/workspace/drive/api/guides/configure-mcp-server",
  },
  jira: {
    icon: SquareKanban,
    name: "Jira",
    text: "Turns a real defect into a work item, and updates it once the test passes.",
    role: "Work and bugs",
    isUsed: false,
    stage: "Track",
    server: "Atlassian MCP",
    href: "https://github.com/atlassian/atlassian-mcp-server",
  },
  tuskr: {
    icon: ClipboardCheck,
    name: "Tuskr",
    text: "Looks up test cases and runs, adds new cases, and marks them as automated.",
    role: "Test cases",
    isUsed: false,
    stage: "Track",
    server: "Community MCP server",
    href: "https://pypi.org/project/tuskr-mcp/",
  },
  calendar: {
    icon: CalendarDays,
    name: "Google Calendar",
    text: "Plans test cycles and release dates, and finds a time that suits the team.",
    role: "Dates",
    isUsed: false,
    stage: "Track",
    server: "Google Calendar MCP",
    href: "https://developers.google.com/workspace/calendar/api/guides/configure-mcp-server",
  },
  github: {
    icon: GitPullRequest,
    name: "GitHub",
    text: "Reads the code and its issues, and opens the fix as a pull request.",
    role: "Code and reviews",
    isUsed: true,
    stage: "Fix",
    server: "GitHub MCP",
    href: "https://github.com/github/github-mcp-server",
  },
  sentry: {
    icon: Activity,
    name: "Sentry",
    text: "Finds the error in the application behind a failed test.",
    role: "Errors",
    isUsed: false,
    stage: "Fix",
    server: "Sentry MCP",
    href: "https://mcp.sentry.dev/",
  },
  vercel: {
    icon: CloudUpload,
    name: "Vercel",
    text: "Checks the deployment of a fix, and reads its logs.",
    role: "Website",
    isUsed: true,
    stage: "Release",
    server: "Vercel MCP",
    href: "https://vercel.com/docs/agent-resources/vercel-mcp",
  },
  supabase: {
    icon: Database,
    name: "Supabase",
    text: "Looks at the tables and logs of the database when stored data is wrong.",
    role: "Database",
    isUsed: true,
    stage: "Release",
    server: "Supabase MCP",
    href: "https://supabase.com/docs/guides/getting-started/mcp",
  },
  allure: {
    icon: ChartColumn,
    name: "Allure",
    text: "Turns the results of a run into a report that shows every step of every test.",
    role: "Test reports",
    isUsed: true,
  },
  testRunner: {
    icon: CirclePlay,
    name: "Test Runner",
    text: "This website. It keeps the test cases, the bugs and the results of every run.",
    role: "Runs and history",
    isUsed: true,
    server: "Test Runner MCP",
  },
  agent: {
    icon: Bot,
    name: "AI agent",
    text: "Reads, compares and drafts across all the tools. People approve what matters.",
    role: "Uses each tool through its MCP server",
    isUsed: false,
  },
};
