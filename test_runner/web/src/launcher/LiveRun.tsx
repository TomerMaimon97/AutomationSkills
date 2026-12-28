import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { Spinner } from "@astryxdesign/core/Spinner";
import { Text } from "@astryxdesign/core/Text";
import { VisuallyHidden } from "@astryxdesign/core/VisuallyHidden";
import { VStack } from "@astryxdesign/core/VStack";
import { Check, Circle, Square } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { Result } from "../components/Result";
import { label } from "../components/Value";
import { SITES } from "../kinds/kind";
import { duration } from "../kinds/runs";
import type { Launch } from "./launch";
import { ResultBar, Tallies } from "./ResultBar";
import type { Slot } from "./schedule";

const PREPARE = 2200;
const COLLECT = 1600;
const REPORTS = 1800;
/** A long run is played faster, so that nobody waits longer than this for its tests. */
const LONGEST = 32_000;
const TICK = 80;
const MOST_LINES = 8;
const MOST_FAILURES = 5;

const STAGES = [
  { name: "Prepare", doing: "Preparing the environment" },
  { name: "Collect", doing: "Collecting tests" },
  { name: "Run", doing: "Running tests" },
  { name: "Report", doing: "Building the reports" },
];

/** Milliseconds since the launch, a few times a second. A hidden tab catches up when shown. */
function useClock(): number {
  const [now, setNow] = useState(0);
  useEffect(() => {
    const start = performance.now();
    const timer = setInterval(() => setNow(performance.now() - start), TICK);
    return () => clearInterval(timer);
  }, []);
  return now;
}

interface LiveRunProps {
  launch: Launch;
  /** Receives the tests that finished, and how long they took. */
  onFinish: (slots: Slot[], length: number) => void;
}

/** Plays a launch: at each moment it shows what the schedule says about that moment. */
export function LiveRun({ launch, onFinish }: LiveRunProps) {
  const { schedule, settings } = launch;
  const now = useClock();
  const heading = useRef<HTMLHeadingElement>(null);
  const speed = Math.max(1, schedule.length / LONGEST);
  const started = PREPARE + COLLECT;
  const ended = started + schedule.length / speed;
  const stage = now < PREPARE ? 0 : now < started ? 1 : now < ended ? 2 : 3;
  const time = Math.min(schedule.length, Math.max(0, (now - started) * speed));
  const finished = stage < 2 ? [] : schedule.slots.filter(({ end }) => end <= time);
  const isOver = now >= ended + REPORTS;

  useEffect(() => heading.current?.focus(), []);
  useEffect(() => {
    if (isOver) onFinish(schedule.slots, schedule.length);
  }, [isOver, onFinish, schedule]);

  const failures = finished.filter(({ result }) => ["failed", "broken"].includes(result.status));
  return (
    <VStack gap={6}>
      <HStack hAlign="between" vAlign="end" gap={4} wrap="wrap">
        <VStack gap={1}>
          <Heading level={2} ref={heading} tabIndex={-1}>
            {label(settings.site, SITES)} on {settings.environment}
          </Heading>
          <code className="command">{launch.command}</code>
        </VStack>
        <Button
          label="Stop"
          icon={<Icon icon={Square} size="sm" color="inherit" />}
          onClick={() => onFinish(finished, time)}
        />
      </HStack>

      <Stages stage={stage} />
      <VisuallyHidden>
        <span role="status">{STAGES[stage]?.doing}</span>
      </VisuallyHidden>

      <VStack gap={3}>
        <HStack hAlign="between" gap={4}>
          <Text weight="medium" hasTabularNumbers>
            {finished.length} of {schedule.slots.length} tests
          </Text>
          <Text color="secondary" hasTabularNumbers>
            {duration(time)}
          </Text>
        </HStack>
        <ResultBar slots={finished} total={schedule.slots.length} />
        <Tallies slots={finished} />
      </VStack>

      <div className="live">
        <VStack gap={6}>
          <VStack gap={2}>
            <Heading level={3}>
              {schedule.workers === 1 ? "1 node" : `${schedule.workers} nodes in parallel`}
            </Heading>
            <ul className="results">
              {Array.from({ length: schedule.workers }, (_, worker) => (
                <Worker
                  key={worker}
                  number={worker}
                  stage={stage}
                  slot={schedule.slots.find(
                    (slot) => slot.worker === worker && slot.start <= time && time < slot.end,
                  )}
                />
              ))}
            </ul>
          </VStack>
          {failures.length > 0 && (
            <VStack gap={2}>
              <Heading level={3}>Failures</Heading>
              <Lines slots={failures.slice(-MOST_FAILURES)} />
            </VStack>
          )}
        </VStack>
        <VStack gap={2}>
          <Heading level={3}>Finished tests</Heading>
          {finished.length === 0 ? (
            <Text color="secondary">They appear here as soon as they finish.</Text>
          ) : (
            <Lines slots={finished.slice(-MOST_LINES)} />
          )}
        </VStack>
      </div>
    </VStack>
  );
}

function Stages({ stage }: { stage: number }) {
  return (
    <ol className="stages">
      {STAGES.map(({ name }, index) => {
        const state = index < stage ? "done" : index === stage ? "active" : "waiting";
        return (
          <li key={name} data-state={state} aria-current={state === "active" ? "step" : undefined}>
            {state === "done" && <Icon icon={Check} size="sm" color="inherit" />}
            {state === "active" && <Spinner size="sm" aria-label="Busy" />}
            {state === "waiting" && <Icon icon={Circle} size="sm" color="inherit" />}
            <span>{name}</span>
          </li>
        );
      })}
    </ol>
  );
}

function Worker(props: { number: number; stage: number; slot: Slot | undefined }) {
  const { number, stage } = props;
  const slot = stage < 2 ? undefined : props.slot;
  const waiting = stage < 2 ? "Waiting for tests" : "Finished";
  return (
    <li className="worker">
      <Text type="code" color="secondary">
        gw{number}
      </Text>
      {slot ? <Spinner size="sm" aria-label="Busy" /> : <span />}
      <Text maxLines={1} color={slot ? "primary" : "secondary"}>
        {slot ? slot.result.title : waiting}
      </Text>
    </li>
  );
}

/** Finished tests, with the newest on top. */
function Lines({ slots }: { slots: Slot[] }) {
  return (
    <ul className="results">
      {slots.toReversed().map(({ result }) => (
        <li key={`${result.test} ${result.parameters}`} className="line">
          <Result status={result.status} />
          <Text maxLines={1}>{result.title}</Text>
          <Text color="secondary" hasTabularNumbers>
            {duration(result.duration_ms)}
          </Text>
        </li>
      ))}
    </ul>
  );
}
