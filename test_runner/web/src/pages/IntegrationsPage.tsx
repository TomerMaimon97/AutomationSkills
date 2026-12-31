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
import { service, SERVICES, STAGES, type NamedService, type ToolId } from "../company/services";
import { AgentDemo } from "../components/AgentDemo";
import { AgentTools } from "../components/AgentTools";
import { AiProviders } from "../components/AiProviders";
import { AutomationFlow } from "../components/AutomationFlow";
import { useLanguage } from "../language/Language";
import { Sections } from "../sections/Sections";

const SECTIONS = [
  { id: "together", icon: Workflow },
  { id: "company", icon: Building2 },
  { id: "agents", icon: Bot },
  { id: "providers", icon: BrainCircuit },
  { id: "services", icon: LayoutGrid },
] as const;

/** The services around an automation repository, in the order of its work. It connects to none. */
export function IntegrationsPage() {
  const { integrations, common } = useLanguage().texts;
  const [tool, setTool] = useState<ToolId | null>(null);
  const showTool = (next: ToolId) => {
    setTool(next);
    const heading = document.getElementById("company-flow");
    const isStill = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    heading?.scrollIntoView({ behavior: isStill ? "auto" : "smooth" });
    heading?.focus({ preventScroll: true });
  };
  return (
    <Sections label={common.sectionsOfThisPage}
      items={SECTIONS.map((section) => ({ ...section, label: integrations.sections[section.id] }))}
    >
      <section id="together" className="story-section" tabIndex={-1}>
        <VStack gap={8}>
          <VStack gap={1}>
            <Heading level={1}>{integrations.title}</Heading>
            <Text as="p" color="secondary" className="intro">
              {integrations.intro}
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
  const { texts } = useLanguage();
  const { list } = texts.integrations;
  const [stage, setStage] = useState("all");
  const [isOnlyUsed, setIsOnlyUsed] = useState(false);
  const shown = (Object.keys(SERVICES) as ToolId[]).filter(
    (id) =>
      (stage === "all" || SERVICES[id].stage === stage) && (!isOnlyUsed || SERVICES[id].isUsed),
  );
  const groups = STAGES.map((name) => ({
    name,
    services: shown.filter((id) => SERVICES[id].stage === name),
  })).filter(({ services }) => services.length > 0);
  return (
    <section id="services" className="story-section" tabIndex={-1}>
      <VStack gap={6}>
        <Heading level={2}>{list.title}</Heading>
        <div className="agent-choices">
          <div className="choice wide-choice">
            <SegmentedControl
              label={list.part}
              value={stage}
              onChange={(value) => startTransition(() => setStage(value))}
            >
              <SegmentedControlItem value="all" label={texts.common.all} />
              {STAGES.map((name) => (
                <SegmentedControlItem key={name} value={name} label={texts.services.stages[name]} />
              ))}
            </SegmentedControl>
          </div>
          <Switch
            label={list.onlyUsed}
            value={isOnlyUsed}
            onChange={(isChecked) => startTransition(() => setIsOnlyUsed(isChecked))}
          />
        </div>
        {groups.length === 0 && (
          <Text color="secondary">{list.noneUsed}</Text>
        )}
        {groups.map(({ name, services }) => (
          <ViewTransition key={name} default="glide">
            <section>
              <VStack gap={2}>
                <Heading level={3}>{texts.services.stages[name]}</Heading>
                <ul className="results">
                  {services.map((id) => (
                    <ServiceRow key={id} {...service(id, texts)} onShow={() => onShow(id)} />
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

function ServiceRow(props: NamedService & { onShow: () => void }) {
  const { integrations, common } = useLanguage().texts;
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
          label={isUsed ? common.usedHere : common.example}
        />
      </span>
      <Link {...(href && { href })} isExternalLink>
        {server}
      </Link>
      <span>
        <Button size="sm" variant="ghost" label={integrations.list.showOne(name)} onClick={onShow}>
          {integrations.list.show}
        </Button>
      </span>
    </li>
  );
}
