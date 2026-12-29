import { Heading } from "@astryxdesign/core/Heading";
import { Icon } from "@astryxdesign/core/Icon";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import {
  Activity,
  AppWindow,
  CalendarDays,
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

import { AgentDemo } from "../components/AgentDemo";
import { AgentTools } from "../components/AgentTools";
import { AutomationFlow } from "../components/AutomationFlow";

interface Service {
  icon: LucideIcon;
  name: string;
  text: string;
  /** This project really uses the service, though not through MCP. */
  isUsed: boolean;
  server: string;
  href: string;
}

const STAGES: { name: string; services: Service[] }[] = [
  {
    name: "Test",
    services: [
      {
        icon: AppWindow,
        name: "Playwright",
        text: "Opens a page in a browser, tries it, and finds the locators for a new test.",
        isUsed: true,
        server: "Playwright MCP",
        href: "https://github.com/microsoft/playwright-mcp",
      },
      {
        icon: Send,
        name: "Postman",
        text: "Keeps the API requests of the team, and tries them before they become tests.",
        isUsed: false,
        server: "Postman MCP",
        href: "https://github.com/postmanlabs/postman-mcp-server",
      },
    ],
  },
  {
    name: "Run",
    services: [
      {
        icon: Workflow,
        name: "Jenkins",
        text: "Starts the tests after a change or every night, and keeps the log of each build.",
        isUsed: false,
        server: "Jenkins MCP plugin",
        href: "https://plugins.jenkins.io/mcp-server/",
      },
      {
        icon: Gauge,
        name: "Grafana",
        text: "Shows how the servers cope during a load test, and warns when they slow down.",
        isUsed: false,
        server: "Grafana MCP",
        href: "https://github.com/grafana/mcp-grafana",
      },
    ],
  },
  {
    name: "Report",
    services: [
      {
        icon: Mail,
        name: "Gmail",
        text: "Emails the summary of a run to the people who need it.",
        isUsed: false,
        server: "Gmail MCP",
        href: "https://developers.google.com/workspace/gmail/api/guides/configure-mcp-server",
      },
      {
        icon: MessagesSquare,
        name: "Google Chat",
        text: "Posts the results of a run in the space of the team.",
        isUsed: false,
        server: "Google Chat MCP",
        href: "https://developers.google.com/workspace/chat/api/guides/configure-mcp-server",
      },
      {
        icon: MessageSquare,
        name: "Slack",
        text: "Tells the team which tests failed, and finds what was already said about them.",
        isUsed: false,
        server: "Slack MCP",
        href: "https://docs.slack.dev/ai/slack-mcp-server/",
      },
      {
        icon: Sheet,
        name: "Google Sheets",
        text: "Holds test data, and collects results to compare them over time.",
        isUsed: false,
        server: "Google Sheets MCP",
        href: "https://developers.google.com/workspace/sheets/api/guides/configure-mcp-server",
      },
      {
        icon: HardDrive,
        name: "Google Drive",
        text: "Stores the reports of earlier runs, and finds them again.",
        isUsed: false,
        server: "Google Drive MCP",
        href: "https://developers.google.com/workspace/drive/api/guides/configure-mcp-server",
      },
    ],
  },
  {
    name: "Track",
    services: [
      {
        icon: SquareKanban,
        name: "Jira",
        text: "Turns a real defect into a work item, and updates it once the test passes.",
        isUsed: false,
        server: "Atlassian MCP",
        href: "https://github.com/atlassian/atlassian-mcp-server",
      },
      {
        icon: ClipboardCheck,
        name: "Tuskr",
        text: "Looks up test cases and runs, adds new cases, and marks them as automated.",
        isUsed: false,
        server: "Community MCP server",
        href: "https://pypi.org/project/tuskr-mcp/",
      },
      {
        icon: CalendarDays,
        name: "Google Calendar",
        text: "Plans test cycles and release dates, and finds a time that suits the team.",
        isUsed: false,
        server: "Google Calendar MCP",
        href: "https://developers.google.com/workspace/calendar/api/guides/configure-mcp-server",
      },
    ],
  },
  {
    name: "Fix",
    services: [
      {
        icon: GitPullRequest,
        name: "GitHub",
        text: "Reads the code and its issues, and opens the fix as a pull request.",
        isUsed: true,
        server: "GitHub MCP",
        href: "https://github.com/github/github-mcp-server",
      },
      {
        icon: Activity,
        name: "Sentry",
        text: "Finds the error in the application behind a failed test.",
        isUsed: false,
        server: "Sentry MCP",
        href: "https://mcp.sentry.dev/",
      },
    ],
  },
  {
    name: "Release",
    services: [
      {
        icon: CloudUpload,
        name: "Vercel",
        text: "Checks the deployment of a fix, and reads its logs.",
        isUsed: true,
        server: "Vercel MCP",
        href: "https://vercel.com/docs/agent-resources/vercel-mcp",
      },
      {
        icon: Database,
        name: "Supabase",
        text: "Looks at the tables and logs of the database when stored data is wrong.",
        isUsed: true,
        server: "Supabase MCP",
        href: "https://supabase.com/docs/guides/getting-started/mcp",
      },
    ],
  },
];

/** The services around an automation repository, in the order of its work. It connects to none. */
export function IntegrationsPage() {
  return (
    <VStack gap={8}>
      <VStack gap={1}>
        <Heading level={1}>Integrations</Heading>
        <Text as="p" color="secondary" className="intro">
          The services that an automation repository works with, from a new test to a released fix.
          Through MCP, an AI agent such as Claude can use each of them directly. “Used here” means
          that this project uses the service itself, not its MCP server. The others are examples.
        </Text>
      </VStack>
      <AutomationFlow />
      <AgentDemo>
        <AgentTools />
      </AgentDemo>
      {STAGES.map(({ name, services }) => (
        <section key={name}>
          <VStack gap={2}>
            <Heading level={2}>{name}</Heading>
            <ul className="results">
              {services.map((service) => (
                <ServiceRow key={service.name} {...service} />
              ))}
            </ul>
          </VStack>
        </section>
      ))}
    </VStack>
  );
}

function ServiceRow({ icon, name, text, isUsed, server, href }: Service) {
  return (
    <li className="integration">
      <span className="how-icon">
        <Icon icon={icon} />
      </span>
      <VStack gap={0}>
        <Text weight="medium">{name}</Text>
        <Text color="secondary">{text}</Text>
      </VStack>
      <span>
        <Token
          size="sm"
          color={isUsed ? "green" : "default"}
          label={isUsed ? "Used here" : "Example"}
        />
      </span>
      <Link href={href} isExternalLink>
        {server}
      </Link>
    </li>
  );
}
