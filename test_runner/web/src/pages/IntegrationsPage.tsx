import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { Icon } from "@astryxdesign/core/Icon";
import { Link } from "@astryxdesign/core/Link";
import { SegmentedControl, SegmentedControlItem } from "@astryxdesign/core/SegmentedControl";
import { Switch } from "@astryxdesign/core/Switch";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import { Bot, BrainCircuit, Building2, LayoutGrid, Workflow } from "lucide-react";
import { startTransition, useState, ViewTransition } from "react";

import { CompanyFlow } from "../company/CompanyFlow";
import { SERVICES, STAGES, type Service, type ToolId } from "../company/services";
import { AgentDemo } from "../components/AgentDemo";
import { AgentTools } from "../components/AgentTools";
import { AiProviders } from "../components/AiProviders";
import { AutomationFlow } from "../components/AutomationFlow";
import { Sections } from "../sections/Sections";

const SECTIONS = [
  { id: "together", label: "Together", icon: Workflow },
  { id: "company", label: "Company", icon: Building2 },
  { id: "agents", label: "AI agents", icon: Bot },
  { id: "providers", label: "AI providers", icon: BrainCircuit },
  { id: "services", label: "Services", icon: LayoutGrid },
];

/** The services around an automation repository, in the order of its work. It connects to none. */
export function IntegrationsPage() {
  const [tool, setTool] = useState<ToolId | null>(null);
  const showTool = (next: ToolId) => {
    setTool(next);
    const heading = document.getElementById("company-flow");
    const isStill = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    heading?.scrollIntoView({ behavior: isStill ? "auto" : "smooth" });
    heading?.focus({ preventScroll: true });
  };
  return (
    <Sections label="Sections of this page" items={SECTIONS}>
      <section id="together" className="story-section" tabIndex={-1}>
        <VStack gap={8}>
          <VStack gap={1}>
            <Heading level={1}>Integrations</Heading>
            <Text as="p" color="secondary" className="intro">
              The services that an automation repository works with, from a new test to a released fix.
              Through MCP, an AI agent such as Claude can use each of them directly. “Used here” means
              that this project uses the service itself, not its MCP server. The others are examples.
            </Text>
          </VStack>
          <AutomationFlow onTool={showTool} />
        </VStack>
      </section>
      <CompanyFlow tool={tool} onTool={setTool} />
      <AgentDemo>
        <AgentTools />
      </AgentDemo>
      <AiProviders />
      <ServiceList onShow={showTool} />
    </Sections>
  );
}

/** The services with an MCP server, by the part of the work that they belong to. */
function ServiceList({ onShow }: { onShow: (tool: ToolId) => void }) {
  const [stage, setStage] = useState("all");
  const [isOnlyUsed, setIsOnlyUsed] = useState(false);
  const shown = (Object.entries(SERVICES) as [ToolId, Service][]).filter(
    ([, service]) => (stage === "all" || service.stage === stage) && (!isOnlyUsed || service.isUsed),
  );
  const groups = STAGES.map((name) => ({
    name,
    services: shown.filter(([, service]) => service.stage === name),
  })).filter(({ services }) => services.length > 0);
  return (
    <section id="services" className="story-section" tabIndex={-1}>
      <VStack gap={6}>
        <Heading level={2}>All services</Heading>
        <div className="agent-choices">
          <div className="choice wide-choice">
            <SegmentedControl
              label="Part of the work"
              value={stage}
              onChange={(value) => startTransition(() => setStage(value))}
            >
              <SegmentedControlItem value="all" label="All" />
              {STAGES.map((name) => (
                <SegmentedControlItem key={name} value={name} label={name} />
              ))}
            </SegmentedControl>
          </div>
          <Switch
            label="Used here only"
            value={isOnlyUsed}
            onChange={(isChecked) => startTransition(() => setIsOnlyUsed(isChecked))}
          />
        </div>
        {groups.length === 0 && (
          <Text color="secondary">This project uses none of the services in this part.</Text>
        )}
        {groups.map(({ name, services }) => (
          <ViewTransition key={name} default="glide">
            <section>
              <VStack gap={2}>
                <Heading level={3}>{name}</Heading>
                <ul className="results">
                  {services.map(([id, service]) => (
                    <ServiceRow key={id} {...service} onShow={() => onShow(id)} />
                  ))}
                </ul>
              </VStack>
            </section>
          </ViewTransition>
        ))}
      </VStack>
    </section>
  );
}

function ServiceRow(props: Service & { onShow: () => void }) {
  const { icon, name, text, isUsed, server, href, onShow } = props;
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
      <Link {...(href && { href })} isExternalLink>
        {server}
      </Link>
      <span>
        <Button size="sm" variant="ghost" label={`Show in the flow: ${name}`} onClick={onShow}>
          Show in the flow
        </Button>
      </span>
    </li>
  );
}
