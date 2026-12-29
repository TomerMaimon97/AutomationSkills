import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { SegmentedControl, SegmentedControlItem } from "@astryxdesign/core/SegmentedControl";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import { Bot, CircleUser, Wrench, type LucideIcon } from "lucide-react";
import { useEffect, useRef, useState, type CSSProperties, type ReactNode } from "react";

// Nothing answers at this address: "example" is reserved for documentation.
const ADDRESS = "https://test-runner.example/mcp";

const AGENTS = {
  claude: {
    label: "Claude Code",
    setup: `claude mcp add --transport http test-runner ${ADDRESS}`,
  },
  codex: { label: "Codex", setup: `codex mcp add test-runner --url ${ADDRESS}` },
  other: {
    label: "Any other agent",
    setup: `{ "mcpServers": { "test-runner": { "type": "http", "url": "${ADDRESS}" } } }`,
  },
};

type Agent = keyof typeof AGENTS;
type Line = { by: "you" | "tool" | "agent"; text: string };

const TASKS = {
  review: {
    label: "Review run",
    lines: [
      { by: "you", text: "Review the latest Toolshop run. Can we release?" },
      { by: "tool", text: 'list_runs(site: "toolshop")' },
      { by: "tool", text: "compare_runs(run_id: 42)" },
      {
        by: "agent",
        text: "Not yet. One test that passed in run 41 now fails: TC-0125, on the checkout page. The other failures are known defects.",
      },
    ],
  },
  analyse: {
    label: "Explain failure",
    lines: [
      { by: "you", text: "Why does TC-0125 fail?" },
      { by: "tool", text: 'analyse_failure(run_id: 42, case_id: "TC-0125")' },
      { by: "tool", text: 'list_bugs(test_case: "TC-0125")' },
      {
        by: "agent",
        text: "It is a real bug, not an unstable test. Confirming twice creates two invoices for one cart, as CHECKOUT-DEFECT-01 describes. I can start on a fix in the code.",
      },
    ],
  },
  plan: {
    label: "Create plan",
    lines: [
      { by: "you", text: "Make a test plan for the checkout before Friday’s release." },
      { by: "tool", text: 'list_test_cases(site: "toolshop", page_name: "checkout")' },
      { by: "tool", text: 'create_test_plan(name: "Checkout release")' },
      {
        by: "agent",
        text: "The plan “Checkout release” is ready. It starts with TC-0124 and TC-0125, because both cover open bugs. Shall I run it on staging?",
      },
    ],
  },
} satisfies Record<string, { label: string; lines: Line[] }>;

type Task = keyof typeof TASKS;

/** A played conversation between an AI agent and the MCP server in test_runner/mcp, which is not switched on. */
export function AgentDemo({ children }: { children?: ReactNode }) {
  const [agent, setAgent] = useState<Agent>("claude");
  const [task, setTask] = useState<Task>("review");
  const talk = useRef<HTMLDivElement>(null);
  const [isSeen, setIsSeen] = useState(false);
  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) => {
      if (!entry?.isIntersecting) return;
      setIsSeen(true);
      observer.disconnect();
    });
    if (talk.current) observer.observe(talk.current);
    return () => observer.disconnect();
  }, []);
  const speakers: Record<Line["by"], { icon: LucideIcon; name: string }> = {
    you: { icon: CircleUser, name: "You" },
    tool: { icon: Wrench, name: "Test Runner MCP" },
    agent: { icon: Bot, name: agent === "other" ? "Your agent" : AGENTS[agent].label },
  };
  return (
    <section>
      <VStack gap={4}>
        <VStack gap={1}>
          <HStack gap={3} vAlign="center" wrap="wrap">
            <Heading level={2}>Works with Claude Code, Codex and other agents</Heading>
            <Token size="sm" label="Demo" />
          </HStack>
          <Text as="p" color="secondary" className="intro">
            Through an MCP server, an AI agent could review test runs, explain failures and create
            test plans here, while it works on your code. The server is part of this project’s code,
            but it is not switched on: the address and these conversations are made up.
          </Text>
        </VStack>
        <div className="agent-choices">
          <div className="choice">
            <SegmentedControl
              label="Agent"
              value={agent}
              onChange={(value) => setAgent(value as Agent)}
            >
              {Object.entries(AGENTS).map(([value, { label }]) => (
                <SegmentedControlItem key={value} value={value} label={label} />
              ))}
            </SegmentedControl>
          </div>
          <div className="choice">
            <SegmentedControl
              label="Task"
              value={task}
              onChange={(value) => setTask(value as Task)}
            >
              {Object.entries(TASKS).map(([value, { label }]) => (
                <SegmentedControlItem key={value} value={value} label={label} />
              ))}
            </SegmentedControl>
          </div>
        </div>
        <div ref={talk} className="agent" data-seen={isSeen || undefined}>
          <code className="command">{AGENTS[agent].setup}</code>
          {/* The key plays the conversation again for another choice. */}
          <ol key={`${agent} ${task}`} className="agent-talk">
            {TASKS[task].lines.map(({ by, text }, index) => (
              <li key={text} style={{ "--line": index } as CSSProperties}>
                <Icon icon={speakers[by].icon} size="sm" />
                <VStack gap={0}>
                  <Text size="sm" color="secondary">
                    {speakers[by].name}
                  </Text>
                  {by === "tool" ? (
                    <code className="command">{text}</code>
                  ) : (
                    <Text as="p">{text}</Text>
                  )}
                </VStack>
              </li>
            ))}
          </ol>
        </div>
        {children}
      </VStack>
    </section>
  );
}
