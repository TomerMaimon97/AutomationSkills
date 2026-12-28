import { Heading } from "@astryxdesign/core/Heading";
import { Icon } from "@astryxdesign/core/Icon";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import {
  Activity,
  AppWindow,
  ClipboardCheck,
  Database,
  GitPullRequest,
  MessageSquare,
  CloudUpload,
  SquareKanban,
  type LucideIcon,
} from "lucide-react";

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
        icon: MessageSquare,
        name: "Slack",
        text: "Tells the team which tests failed, and finds what was already said about them.",
        isUsed: false,
        server: "Slack MCP",
        href: "https://docs.slack.dev/ai/slack-mcp-server/",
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
