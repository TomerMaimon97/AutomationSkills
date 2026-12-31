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
import { useLanguage } from "../language/Language";
import type { Texts } from "../language/en";
import { useSeen } from "./useSeen";

type FlowTexts = Texts["integrations"]["flow"];

interface Step {
  icon: LucideIcon;
  id: keyof FlowTexts["steps"];
  /** The tool that the bigger flow opens. */
  tool: ToolId;
}

interface Line {
  path: string;
  /** Seconds after the start of the flow. */
  at: number;
}

interface Stage {
  id: keyof FlowTexts["stages"];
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
    id: "plan",
    at: 0,
    steps: [{ icon: ClipboardList, id: "plan", tool: "tuskr" }],
    lines: [],
  },
  {
    id: "start",
    at: 1,
    steps: [
      { icon: Pointer, id: "hand", tool: "playwright" },
      { icon: Workflow, id: "pipeline", tool: "jenkins" },
      { icon: MoonStar, id: "nightly", tool: "jenkins" },
    ],
    lines: split(0.2),
  },
  {
    id: "run",
    at: 2,
    steps: [{ icon: AppWindow, id: "browser", tool: "playwright" }],
    lines: join(1.2),
  },
  {
    id: "report",
    at: 3,
    steps: [
      { icon: ChartColumn, id: "report", tool: "allure" },
      { icon: ClipboardCheck, id: "results", tool: "tuskr" },
      { icon: Bug, id: "bug", tool: "jira" },
    ],
    lines: split(2.2),
  },
  {
    id: "notify",
    at: 4.2,
    steps: [
      { icon: Mail, id: "email", tool: "gmail" },
      { icon: MessageSquare, id: "message", tool: "slack" },
      { icon: CalendarDays, id: "date", tool: "calendar" },
    ],
    lines: [...join(3.2, GAP / 2), ...split(3.7, GAP / 2)],
  },
];

function startsAt(seconds: number): CSSProperties {
  return { "--at": `${seconds}s` } as CSSProperties;
}

/** An example of how the services work together, from the plan of a test cycle to its emails. */
export function AutomationFlow({ onTool }: { onTool: (tool: ToolId) => void }) {
  const { flow } = useLanguage().texts.integrations;
  const { ref, isVisible } = useSeen<HTMLDivElement>();
  const [isPaused, setIsPaused] = useState(false);
  const [detail, setDetail] = useState<Step["id"] | null>(null);
  const label = isPaused ? flow.play : flow.pause;
  return (
    <section>
      <VStack gap={4}>
        <HStack gap={4} hAlign="between" vAlign="center">
          <Heading level={2}>{flow.title}</Heading>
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
          {/* Its lines run from left to right in every language. */}
          <ol dir="ltr" className="flow-stages">
            {STAGES.map((stage) => (
              <FlowStage key={stage.id} {...stage} onTool={onTool} onPoint={setDetail} />
            ))}
          </ol>
          <div className="flow-back">
            <span aria-hidden="true" />
            <span aria-hidden="true" />
            <span aria-hidden="true" />
            <Text as="p" size="sm" color="secondary">
              {flow.back}
            </Text>
          </div>
        </div>
        {/* Not a tooltip, which would cover the steps beside it. */}
        <p className="flow-detail" role="status">
          {detail ? flow.steps[detail].detail : flow.point}
        </p>
        <Text as="p" color="secondary" className="intro">
          {flow.note}
        </Text>
      </VStack>
    </section>
  );
}

interface FlowStageProps extends Stage {
  onTool: (tool: ToolId) => void;
  onPoint: (step: Step["id"] | null) => void;
}

function FlowStage(props: FlowStageProps) {
  const { id, at, steps, lines, onTool, onPoint } = props;
  const { flow } = useLanguage().texts.integrations;
  const [pointed, setPointed] = useState<number | null>(null);
  const point = (index: number | null) => {
    setPointed(index);
    onPoint(index === null ? null : (steps[index]?.id ?? null));
  };
  // The lines that join belong to every step, and those that split each belong to one.
  const joining = steps.length === 1 ? lines.length : lines.length - ROWS.length;
  const isLit = (line: number) =>
    pointed !== null && (line < joining || line - joining === pointed);
  return (
    <li className="flow-stage" style={startsAt(at)}>
      <Heading level={3}>{flow.stages[id]}</Heading>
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
          {steps.map(({ icon, id: step, tool }, index) => (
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
                <Text weight="medium">{flow.steps[step].name}</Text>
                <Text size="sm" color="secondary">
                  {flow.steps[step].text}
                </Text>
              </button>
            </li>
          ))}
        </ul>
      </div>
    </li>
  );
}
