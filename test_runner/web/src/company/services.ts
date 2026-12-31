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

import type { Texts } from "../language/en";

export const STAGES = ["test", "run", "report", "track", "fix", "release"] as const;
export type Stage = (typeof STAGES)[number];

export interface Service {
  icon: LucideIcon;
  /** Missing where the name is a text of its own. */
  name?: string;
  /** This project really uses the service, though not through MCP. */
  isUsed: boolean;
  /** The part of the work it belongs to. Without one, only the map shows it. */
  stage?: Stage;
  /** The name of its MCP server. Missing for the community one. */
  server?: string;
  href?: string;
}

/** A service with its texts in one language. */
export interface NamedService extends Service {
  name: string;
  text: string;
  /** What it does, in two or three words for the map. */
  role: string;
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
    isUsed: true,
    stage: "test",
    server: "Playwright MCP",
    href: "https://github.com/microsoft/playwright-mcp",
  },
  postman: {
    icon: Send,
    name: "Postman",
    isUsed: false,
    stage: "test",
    server: "Postman MCP",
    href: "https://github.com/postmanlabs/postman-mcp-server",
  },
  jenkins: {
    icon: Workflow,
    name: "Jenkins",
    isUsed: false,
    stage: "run",
    server: "Jenkins MCP plugin",
    href: "https://plugins.jenkins.io/mcp-server/",
  },
  grafana: {
    icon: Gauge,
    name: "Grafana",
    isUsed: false,
    stage: "run",
    server: "Grafana MCP",
    href: "https://github.com/grafana/mcp-grafana",
  },
  gmail: {
    icon: Mail,
    name: "Gmail",
    isUsed: false,
    stage: "report",
    server: "Gmail MCP",
    href: "https://developers.google.com/workspace/gmail/api/guides/configure-mcp-server",
  },
  chat: {
    icon: MessagesSquare,
    name: "Google Chat",
    isUsed: false,
    stage: "report",
    server: "Google Chat MCP",
    href: "https://developers.google.com/workspace/chat/api/guides/configure-mcp-server",
  },
  slack: {
    icon: MessageSquare,
    name: "Slack",
    isUsed: false,
    stage: "report",
    server: "Slack MCP",
    href: "https://docs.slack.dev/ai/slack-mcp-server/",
  },
  sheets: {
    icon: Sheet,
    name: "Google Sheets",
    isUsed: false,
    stage: "report",
    server: "Google Sheets MCP",
    href: "https://developers.google.com/workspace/sheets/api/guides/configure-mcp-server",
  },
  drive: {
    icon: HardDrive,
    name: "Google Drive",
    isUsed: false,
    stage: "report",
    server: "Google Drive MCP",
    href: "https://developers.google.com/workspace/drive/api/guides/configure-mcp-server",
  },
  jira: {
    icon: SquareKanban,
    name: "Jira",
    isUsed: false,
    stage: "track",
    server: "Atlassian MCP",
    href: "https://github.com/atlassian/atlassian-mcp-server",
  },
  tuskr: {
    icon: ClipboardCheck,
    name: "Tuskr",
    isUsed: false,
    stage: "track",
    href: "https://pypi.org/project/tuskr-mcp/",
  },
  calendar: {
    icon: CalendarDays,
    name: "Google Calendar",
    isUsed: false,
    stage: "track",
    server: "Google Calendar MCP",
    href: "https://developers.google.com/workspace/calendar/api/guides/configure-mcp-server",
  },
  github: {
    icon: GitPullRequest,
    name: "GitHub",
    isUsed: true,
    stage: "fix",
    server: "GitHub MCP",
    href: "https://github.com/github/github-mcp-server",
  },
  sentry: {
    icon: Activity,
    name: "Sentry",
    isUsed: false,
    stage: "fix",
    server: "Sentry MCP",
    href: "https://mcp.sentry.dev/",
  },
  vercel: {
    icon: CloudUpload,
    name: "Vercel",
    isUsed: true,
    stage: "release",
    server: "Vercel MCP",
    href: "https://vercel.com/docs/agent-resources/vercel-mcp",
  },
  supabase: {
    icon: Database,
    name: "Supabase",
    isUsed: true,
    stage: "release",
    server: "Supabase MCP",
    href: "https://supabase.com/docs/guides/getting-started/mcp",
  },
  allure: {
    icon: ChartColumn,
    name: "Allure",
    isUsed: true,
  },
  testRunner: {
    icon: CirclePlay,
    name: "Test Runner",
    isUsed: true,
    server: "Test Runner MCP",
  },
  agent: {
    icon: Bot,
    isUsed: false,
  },
};

export function service(tool: ToolId, { services }: Texts): NamedService {
  const { name = services.agent, href, server, ...rest } = SERVICES[tool];
  const named = server ?? (href && services.communityServer);
  return {
    ...rest,
    ...services.tools[tool],
    name,
    ...(href && { href }),
    ...(named && { server: named }),
  };
}
