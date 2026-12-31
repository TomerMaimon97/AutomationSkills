import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { SegmentedControl, SegmentedControlItem } from "@astryxdesign/core/SegmentedControl";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import { Bot, CircleUser, RotateCcw, Wrench, type LucideIcon } from "lucide-react";
import { useState, type CSSProperties, type ReactNode } from "react";

import { useLanguage } from "../language/Language";
import { useSeen } from "./useSeen";

// Nothing answers at this address: "example" is reserved for documentation.
const ADDRESS = "https://test-runner.example/mcp";

const AGENTS = {
  claude: {
    label: "Claude Code",
    setup: `claude mcp add --transport http test-runner ${ADDRESS}`,
  },
  codex: { label: "Codex", setup: `codex mcp add test-runner --url ${ADDRESS}` },
  other: {
    setup: `{ "mcpServers": { "test-runner": { "type": "http", "url": "${ADDRESS}" } } }`,
  },
};

type Agent = keyof typeof AGENTS;
type Line = { by: "you" | "tool" | "agent"; text: string };

/** What the agent calls to find each answer. The conversations around them are texts. */
const CALLS = {
  review: ['list_runs(site: "toolshop")', "compare_runs(run_id: 42)"],
  analyse: [
    'analyse_failure(run_id: 42, case_id: "TC-0125")',
    'list_bugs(test_case: "TC-0125")',
  ],
  plan: [
    'list_test_cases(site: "toolshop", page_name: "checkout")',
    'create_test_plan(name: "Checkout release")',
  ],
};

type Task = keyof typeof CALLS;

/** Milliseconds from one word to the next, and for the work of one tool. The latter is in motion.css. */
const WORD = 45;
const WORK = 900;

/** When each line starts: after the one before it was typed, or its tool was ready. */
function startsOf(lines: Line[]): number[] {
  let at = 200;
  return lines.map(({ by, text }) => {
    const start = at;
    at += by === "tool" ? WORK : text.split(" ").length * WORD + 400;
    return start;
  });
}

/** Text that appears word by word. All of it is in the page at once, also for screen readers. */
function Typed({ text }: { text: string }) {
  return text.split(" ").map((word, index) => (
    <span key={index} className="typed" style={{ "--word": index } as CSSProperties}>
      {word}{" "}
    </span>
  ));
}

/** A played conversation between an AI agent and the MCP server in test_runner/mcp, which is not switched on. */
export function AgentDemo({ children }: { children?: ReactNode }) {
  const { integrations, common } = useLanguage().texts;
  const { agents } = integrations;
  const [agent, setAgent] = useState<Agent>("claude");
  const [task, setTask] = useState<Task>("review");
  const [round, setRound] = useState(0);
  const { ref, isSeen } = useSeen<HTMLDivElement>();
  const { question, answer } = agents.tasks[task];
  const lines: Line[] = [
    { by: "you", text: question },
    ...CALLS[task].map((text) => ({ by: "tool" as const, text })),
    { by: "agent", text: answer },
  ];
  const starts = startsOf(lines);
  const speakers: Record<Line["by"], { icon: LucideIcon; name: string }> = {
    you: { icon: CircleUser, name: agents.you },
    tool: { icon: Wrench, name: "Test Runner MCP" },
    agent: { icon: Bot, name: agent === "other" ? agents.yourAgent : AGENTS[agent].label },
  };
  return (
    <section id="agents" className="story-section" tabIndex={-1}>
      <VStack gap={4}>
        <VStack gap={1}>
          <HStack gap={3} vAlign="center" wrap="wrap">
            <Heading level={2}>{agents.title}</Heading>
            <Token size="sm" label={common.demo} />
          </HStack>
          <Text as="p" color="secondary" className="intro">
            {agents.intro}
          </Text>
        </VStack>
        <div className="agent-choices">
          <div className="choice">
            <SegmentedControl
              label={agents.agent}
              value={agent}
              onChange={(value) => setAgent(value as Agent)}
            >
              <SegmentedControlItem value="claude" label={AGENTS.claude.label} />
              <SegmentedControlItem value="codex" label={AGENTS.codex.label} />
              <SegmentedControlItem value="other" label={agents.anyOther} />
            </SegmentedControl>
          </div>
          <div className="choice">
            <SegmentedControl
              label={agents.task}
              value={task}
              onChange={(value) => setTask(value as Task)}
            >
              {Object.entries(agents.tasks).map(([value, { name }]) => (
                <SegmentedControlItem key={value} value={value} label={name} />
              ))}
            </SegmentedControl>
          </div>
        </div>
        <div ref={ref} className="agent" data-seen={isSeen || undefined}>
          <code className="command">{AGENTS[agent].setup}</code>
          {/* The key plays the conversation again for another choice. */}
          <ol key={`${agent} ${task} ${round}`} className="agent-talk">
            {lines.map(({ by, text }, index) => (
              <li
                key={text}
                data-by={by}
                style={{ "--at": `${starts[index]}ms` } as CSSProperties}
              >
                <Icon icon={speakers[by].icon} size="sm" />
                <VStack gap={0}>
                  <Text size="sm" color="secondary">
                    {speakers[by].name}
                  </Text>
                  {by === "tool" ? (
                    <code className="command">{text}</code>
                  ) : (
                    <Text as="p">
                      <Typed text={text} />
                    </Text>
                  )}
                </VStack>
              </li>
            ))}
          </ol>
          <div className="agent-again">
            <Button
              size="sm"
              variant="ghost"
              label={agents.again}
              icon={<Icon icon={RotateCcw} size="sm" color="inherit" />}
              onClick={() => setRound(round + 1)}
            />
          </div>
        </div>
        {children}
      </VStack>
    </section>
  );
}
