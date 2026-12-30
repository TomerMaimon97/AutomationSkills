import { Heading } from "@astryxdesign/core/Heading";
import { Icon } from "@astryxdesign/core/Icon";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import { useState } from "react";

import { CompanyFlow } from "../company/CompanyFlow";
import { SERVICES, STAGES, type Service, type ToolId } from "../company/services";
import { AgentDemo } from "../components/AgentDemo";
import { AgentTools } from "../components/AgentTools";
import { AutomationFlow } from "../components/AutomationFlow";

/** The services around an automation repository, in the order of its work. It connects to none. */
export function IntegrationsPage() {
  const [tool, setTool] = useState<ToolId | null>(null);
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
      <CompanyFlow tool={tool} onTool={setTool} />
      <AgentDemo>
        <AgentTools />
      </AgentDemo>
      {STAGES.map((name) => (
        <section key={name}>
          <VStack gap={2}>
            <Heading level={2}>{name}</Heading>
            <ul className="results">
              {Object.values(SERVICES).filter(({ stage }) => stage === name).map((service) => (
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
