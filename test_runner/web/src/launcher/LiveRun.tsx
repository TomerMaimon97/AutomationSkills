import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { Spinner } from "@astryxdesign/core/Spinner";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { Square } from "lucide-react";
import { useEffect, useRef } from "react";

import { Result } from "../components/Result";
import { nameOf } from "../kinds/kind";
import { useLanguage } from "../language/Language";
import type { Launch } from "./launch";
import { ResultBar, Tallies } from "./ResultBar";
import type { Slot } from "./schedule";
import { Stages } from "./Stages";
import { usePlayback } from "./usePlayback";

const MOST_LINES = 8;
const MOST_FAILURES = 5;

interface LiveRunProps {
  launch: Launch;
  /** Receives the tests that finished, and how long they took. */
  onFinish: (slots: Slot[], length: number) => void;
}

/** Plays a launch: at each moment it shows what the schedule says about that moment. */
export function LiveRun({ launch, onFinish }: LiveRunProps) {
  const { schedule, settings } = launch;
  const { texts, format } = useLanguage();
  const { where, live } = texts.launcher;
  const heading = useRef<HTMLHeadingElement>(null);
  const { stage, time, isOver } = usePlayback(schedule.length);
  const finished = stage < 2 ? [] : schedule.slots.filter(({ end }) => end <= time);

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
            {where(nameOf(settings.site), settings.environment)}
          </Heading>
          <code className="command">{launch.command}</code>
        </VStack>
        <Button
          label={live.stop}
          icon={<Icon icon={Square} size="sm" color="inherit" />}
          onClick={() => onFinish(finished, time)}
        />
      </HStack>

      <Stages stage={stage} />

      <VStack gap={3}>
        <HStack hAlign="between" gap={4}>
          <Text weight="medium" hasTabularNumbers>
            {live.testsOf(finished.length, schedule.slots.length)}
          </Text>
          <Text color="secondary" hasTabularNumbers>
            {format.duration(time)}
          </Text>
        </HStack>
        <ResultBar slots={finished} total={schedule.slots.length} />
        <Tallies slots={finished} />
      </VStack>

      <div className="live">
        <VStack gap={6}>
          <VStack gap={2}>
            <Heading level={3}>
              {live.nodes(schedule.workers)}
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
              <Heading level={3}>{live.failures}</Heading>
              <Lines slots={failures.slice(-MOST_FAILURES)} />
            </VStack>
          )}
        </VStack>
        <VStack gap={2}>
          <Heading level={3}>{live.finishedTests}</Heading>
          {finished.length === 0 ? (
            <Text color="secondary">{live.appearHere}</Text>
          ) : (
            <Lines slots={finished.slice(-MOST_LINES)} />
          )}
        </VStack>
      </div>
    </VStack>
  );
}

function Worker(props: { number: number; stage: number; slot: Slot | undefined }) {
  const { number, stage } = props;
  const { launcher, common } = useLanguage().texts;
  const slot = stage < 2 ? undefined : props.slot;
  const waiting = stage < 2 ? launcher.live.waiting : launcher.live.finished;
  return (
    <li className="worker">
      <Text type="code" color="secondary">
        gw{number}
      </Text>
      {slot ? <Spinner size="sm" aria-label={common.busy} /> : <span />}
      <Text maxLines={1} color={slot ? "primary" : "secondary"}>
        {slot ? <bdi>{slot.result.title}</bdi> : waiting}
      </Text>
    </li>
  );
}

/** Finished tests, with the newest on top. */
function Lines({ slots }: { slots: Slot[] }) {
  const { format } = useLanguage();
  return (
    <ul className="results">
      {slots.toReversed().map(({ result }) => (
        <li key={`${result.test} ${result.parameters}`} className="line">
          <Result status={result.status} />
          <Text maxLines={1}><bdi>{result.title}</bdi></Text>
          <Text color="secondary" hasTabularNumbers>
            {format.duration(result.duration_ms)}
          </Text>
        </li>
      ))}
    </ul>
  );
}
