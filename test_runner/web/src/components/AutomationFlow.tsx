import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { IconButton } from "@astryxdesign/core/IconButton";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import {
  AppWindow,
  Bug,
  CalendarDays,
  ChartColumn,
  ClipboardCheck,
  ClipboardList,
  Mail,
  MessageSquare,
  MoonStar,
  Pause,
  Play,
  Pointer,
  Workflow,
  type LucideIcon,
} from "lucide-react";
import { useState, type CSSProperties } from "react";

import type { ToolId } from "../company/services";
import { useSeen } from "./useSeen";

interface Step {
  icon: LucideIcon;
  name: string;
  text: string;
  /** The tool that the bigger flow opens. */
  tool: ToolId;
  detail: string;
}

interface Line {
  path: string;
  /** Seconds after the start of the flow. */
  at: number;
}

interface Stage {
  name: string;
  /** When the pulse reaches the stage, in seconds after the start of the flow. */
  at: number;
  steps: Step[];
  /** The lines that lead to the stage. */
  lines: Line[];
}

// The gap between two stages, and the middle of each row. The sizes are also in app.css.
const GAP = 56;
const HEIGHT = 288;
const ROWS = [40, 144, 248];
const MIDDLE = 144;

function curve(x: number, y: number, toX: number, toY: number): string {
  const half = (x + toX) / 2;
  return `M${x} ${y}C${half} ${y} ${half} ${toY} ${toX} ${toY}`;
}

function split(at: number, x = 0): Line[] {
  return ROWS.map((row) => ({ path: curve(x, MIDDLE, GAP, row), at }));
}

function join(at: number, toX = GAP): Line[] {
  return ROWS.map((row) => ({ path: curve(0, row, toX, MIDDLE), at }));
}

const STAGES: Stage[] = [
  {
    name: "Plan",
    at: 0,
    steps: [{ icon: ClipboardList, name: "Tuskr", text: "Plans the cycle", tool: "tuskr", detail: "Holds the test cases, and groups those of this cycle into a plan." }],
    lines: [],
  },
  {
    name: "Start",
    at: 1,
    steps: [
      { icon: Pointer, name: "By hand", text: "One test or a suite", tool: "playwright", detail: "A tester starts one test or a suite, for example while writing it." },
      { icon: Workflow, name: "CI/CD", text: "GitHub Actions or Jenkins", tool: "jenkins", detail: "A pipeline tests every change before it is merged." },
      { icon: MoonStar, name: "Nightly", text: "Every night, by schedule", tool: "jenkins", detail: "The full set runs while nobody works, so the results wait in the morning." },
    ],
    lines: split(0.2),
  },
  {
    name: "Run",
    at: 2,
    steps: [{ icon: AppWindow, name: "Playwright", text: "Runs the tests with pytest", tool: "playwright", detail: "Opens the site in a browser and checks it as a visitor would." }],
    lines: join(1.2),
  },
  {
    name: "Report",
    at: 3,
    steps: [
      { icon: ChartColumn, name: "Allure", text: "Shows every step", tool: "allure", detail: "Turns the results into a report, with the log and picture of each failure." },
      { icon: ClipboardCheck, name: "Tuskr", text: "Records the results", tool: "tuskr", detail: "Marks each case of the plan as passed or failed." },
      { icon: Bug, name: "Jira", text: "Opens a bug", tool: "jira", detail: "A failure that is a real defect becomes a bug with steps to repeat it." },
    ],
    lines: split(2.2),
  },
  {
    name: "Notify",
    at: 4.2,
    steps: [
      { icon: Mail, name: "Gmail", text: "Emails the summary", tool: "gmail", detail: "People who do not follow every run get one email about it." },
      { icon: MessageSquare, name: "Slack", text: "Tells the team", tool: "slack", detail: "The team reads what failed where it already talks." },
      { icon: CalendarDays, name: "Calendar", text: "Books the next cycle", tool: "calendar", detail: "The next cycle gets a date that suits the team." },
    ],
    lines: [...join(3.2, GAP / 2), ...split(3.7, GAP / 2)],
  },
];

function startsAt(seconds: number): CSSProperties {
  return { "--at": `${seconds}s` } as CSSProperties;
}

/** An example of how the services work together, from the plan of a test cycle to its emails. */
export function AutomationFlow({ onTool }: { onTool: (tool: ToolId) => void }) {
  const { ref, isVisible } = useSeen<HTMLDivElement>();
  const [isPaused, setIsPaused] = useState(false);
  const [detail, setDetail] = useState<string | null>(null);
  const label = isPaused ? "Play the animation" : "Pause the animation";
  return (
    <section>
      <VStack gap={4}>
        <HStack gap={4} hAlign="between" vAlign="center">
          <Heading level={2}>How it works together</Heading>
          <div className="flow-pause">
            <IconButton
              variant="ghost"
              label={label}
              tooltip={label}
              icon={<Icon icon={isPaused ? Play : Pause} />}
              onClick={() => setIsPaused(!isPaused)}
            />
          </div>
        </HStack>
        <div ref={ref} className="flow" data-moving={(isVisible && !isPaused) || undefined}>
          <ol className="flow-stages">
            {STAGES.map((stage) => (
              <FlowStage key={stage.name} {...stage} onTool={onTool} onPoint={setDetail} />
            ))}
          </ol>
          <div className="flow-back">
            <span aria-hidden="true" />
            <span aria-hidden="true" />
            <span aria-hidden="true" />
            <Text as="p" size="sm" color="secondary">
              Results go back into the next plan
            </Text>
          </div>
        </div>
        {/* Not a tooltip, which would cover the steps beside it. */}
        <p className="flow-detail" role="status">
          {detail ?? "Point at a step to read what it does."}
        </p>
        <Text as="p" color="secondary" className="intro">
          This is an example of a team’s setup. In this project the pipeline is started by hand, and
          there is no nightly run. Choose a step to find its tool in the bigger flow below.
        </Text>
      </VStack>
    </section>
  );
}

interface FlowStageProps extends Stage {
  onTool: (tool: ToolId) => void;
  onPoint: (detail: string | null) => void;
}

function FlowStage(props: FlowStageProps) {
  const { name, at, steps, lines, onTool, onPoint } = props;
  const [pointed, setPointed] = useState<number | null>(null);
  const point = (index: number | null) => {
    setPointed(index);
    onPoint(index === null ? null : (steps[index]?.detail ?? null));
  };
  // The lines that join belong to every step, and those that split each belong to one.
  const joining = steps.length === 1 ? lines.length : lines.length - ROWS.length;
  const isLit = (line: number) =>
    pointed !== null && (line < joining || line - joining === pointed);
  return (
    <li className="flow-stage" style={startsAt(at)}>
      <Heading level={3}>{name}</Heading>
      <div className="flow-body">
        {lines.length > 0 && (
          <svg aria-hidden="true" width={GAP} height={HEIGHT} viewBox={`0 0 ${GAP} ${HEIGHT}`}>
            {lines.map(({ path }, index) => (
              <path key={path} d={path} data-lit={isLit(index) || undefined} />
            ))}
            {lines.map(({ path, at: start }) => (
              <path
                key={path}
                className="flow-pulse"
                d={path}
                pathLength={100}
                style={startsAt(start)}
              />
            ))}
          </svg>
        )}
        <ul className="flow-steps">
          {steps.map(({ icon, name: step, text, tool }, index) => (
            <li key={step}>
              <button
                type="button"
                className="flow-step"
                onClick={() => onTool(tool)}
                onPointerEnter={() => point(index)}
                onPointerLeave={() => point(null)}
                onFocus={() => point(index)}
                onBlur={() => point(null)}
              >
                <Icon icon={icon} size="sm" />
                <Text weight="medium">{step}</Text>
                <Text size="sm" color="secondary">
                  {text}
                </Text>
              </button>
            </li>
          ))}
        </ul>
      </div>
    </li>
  );
}
