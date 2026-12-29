import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { Square } from "lucide-react";
import { useEffect, useRef } from "react";

import { label } from "../components/Value";
import { SITES } from "../kinds/kind";
import { duration } from "../kinds/runs";
import { LoadFigures } from "./LoadFigures";
import { until, type LoadLaunch } from "./loadRun";
import { Stages } from "./Stages";
import { usePlayback } from "./usePlayback";

interface LiveLoadProps {
  launch: LoadLaunch;
  /** Receives the part of the launch that was played. */
  onFinish: (launch: LoadLaunch) => void;
}

/** Plays a load or stress launch: at each moment it shows what was measured until then. */
export function LiveLoad({ launch, onFinish }: LiveLoadProps) {
  const { settings, steps } = launch;
  const { stage, time, isOver } = usePlayback(launch.length);
  const heading = useRef<HTMLHeadingElement>(null);
  const played = until(launch, time);
  const step = played.steps.length;

  useEffect(() => heading.current?.focus(), []);
  useEffect(() => {
    if (isOver) onFinish(launch);
  }, [isOver, onFinish, launch]);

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
          onClick={() => onFinish(played)}
        />
      </HStack>
      <Stages stage={stage} />
      <HStack hAlign="between" gap={4}>
        <Text weight="medium" hasTabularNumbers>
          {steps.length > 1 ? `Step ${Math.max(1, step)} of ${steps.length}` : "Visitors are searching"}
        </Text>
        <Text color="secondary" hasTabularNumbers>
          {duration(time)}
        </Text>
      </HStack>
      <LoadFigures launch={played} visitors={played.steps.at(-1)?.visitors ?? 0} />
    </VStack>
  );
}
