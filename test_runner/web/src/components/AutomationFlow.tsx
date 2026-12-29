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
import { useEffect, useRef, useState, type CSSProperties } from "react";

interface Step {
  icon: LucideIcon;
  name: string;
  text: string;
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
    steps: [{ icon: ClipboardList, name: "Tuskr", text: "Plans the cycle" }],
    lines: [],
  },
  {
    name: "Start",
    at: 1,
    steps: [
      { icon: Pointer, name: "By hand", text: "One test or a suite" },
      { icon: Workflow, name: "CI/CD", text: "GitHub Actions or Jenkins" },
      { icon: MoonStar, name: "Nightly", text: "Every night, by schedule" },
    ],
    lines: split(0.2),
  },
  {
    name: "Run",
    at: 2,
    steps: [{ icon: AppWindow, name: "Playwright", text: "Runs the tests with pytest" }],
    lines: join(1.2),
  },
  {
    name: "Report",
    at: 3,
    steps: [
      { icon: ChartColumn, name: "Allure", text: "Shows every step" },
      { icon: ClipboardCheck, name: "Tuskr", text: "Records the results" },
      { icon: Bug, name: "Jira", text: "Opens a bug" },
    ],
    lines: split(2.2),
  },
  {
    name: "Notify",
    at: 4.2,
    steps: [
      { icon: Mail, name: "Gmail", text: "Emails the summary" },
      { icon: MessageSquare, name: "Slack", text: "Tells the team" },
      { icon: CalendarDays, name: "Calendar", text: "Books the next cycle" },
    ],
    lines: [...join(3.2, GAP / 2), ...split(3.7, GAP / 2)],
  },
];

function startsAt(seconds: number): CSSProperties {
  return { "--at": `${seconds}s` } as CSSProperties;
}

/** An example of how the services work together, from the plan of a test cycle to its emails. */
export function AutomationFlow() {
  const drawing = useRef<HTMLDivElement>(null);
  const [isVisible, setIsVisible] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) =>
      setIsVisible(entry?.isIntersecting ?? false),
    );
    if (drawing.current) observer.observe(drawing.current);
    return () => observer.disconnect();
  }, []);
  const label = isPaused ? "Play the animation" : "Pause the animation";
  return (
    <section>
      <VStack gap={4}>
        <HStack gap={4} justify="between" align="center">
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
        <div ref={drawing} className="flow" data-moving={(isVisible && !isPaused) || undefined}>
          <ol className="flow-stages">
            {STAGES.map((stage) => (
              <FlowStage key={stage.name} {...stage} />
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
        <Text as="p" color="secondary" className="intro">
          This is an example of a team’s setup. In this project the pipeline is started by hand, and
          there is no nightly run.
        </Text>
      </VStack>
    </section>
  );
}

function FlowStage({ name, at, steps, lines }: Stage) {
  return (
    <li className="flow-stage" style={startsAt(at)}>
      <Heading level={3}>{name}</Heading>
      <div className="flow-body">
        {lines.length > 0 && (
          <svg aria-hidden="true" width={GAP} height={HEIGHT} viewBox={`0 0 ${GAP} ${HEIGHT}`}>
            {lines.map(({ path }) => (
              <path key={path} d={path} />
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
          {steps.map(({ icon, name: step, text }) => (
            <li key={step} className="flow-step">
              <Icon icon={icon} size="sm" />
              <Text weight="medium">{step}</Text>
              <Text size="sm" color="secondary">
                {text}
              </Text>
            </li>
          ))}
        </ul>
      </div>
    </li>
  );
}
