import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { IconButton } from "@astryxdesign/core/IconButton";
import { SegmentedControl, SegmentedControlItem } from "@astryxdesign/core/SegmentedControl";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import { ChevronLeft, ChevronRight, Pause, Play, RotateCcw } from "lucide-react";
import { lazy, Suspense } from "react";

import { useSeen } from "../components/useSeen";
import "./company.css";
import { SERVICES, type ToolId } from "./services";
import { StepPanel } from "./StepPanel";
import { STORIES, type Story } from "./stories";
import { ToolPanel } from "./ToolPanel";
import { useStory, type Playing } from "./useStory";

// The map needs React Flow, and the rest of the page does not wait for it.
const CompanyMap = lazy(() =>
  import("./CompanyMap").then((module) => ({ default: module.CompanyMap })),
);

interface Props {
  tool: ToolId | null;
  onTool: (tool: ToolId | null) => void;
}

/** How the tools of a large company work together, as stories that people can play. */
export function CompanyFlow({ tool, onTool }: Props) {
  const { ref, isVisible } = useSeen<HTMLDivElement>();
  const story = useStory(isVisible && tool === null);
  // Moving in the story always leaves the tool that was open.
  const playing: Playing = {
    ...story,
    isPlaying: story.isPlaying && tool === null,
    show: (index) => {
      onTool(null);
      story.show(index);
    },
    play: (next, index) => {
      onTool(null);
      story.play(next, index);
    },
  };
  const choose = (next: ToolId | null) => {
    if (next) story.pause();
    onTool(next);
  };
  const start = (id: string) => {
    const next = STORIES.find((one) => one.id === id);
    if (next) playing.play(next, 0);
  };
  return (
    <section id="company" className="story-section" tabIndex={-1}>
      <VStack gap={4}>
        <VStack gap={1}>
          <HStack gap={3} vAlign="center" wrap="wrap">
            <Heading level={2} id="company-flow" tabIndex={-1}>
              How a large company works
            </Heading>
            <Token size="sm" label="Demo" />
          </HStack>
          <Text as="p" color="secondary" className="intro">
            Follow a bug, a feature or a release through every tool, or choose a tool to see what it
            does. The company and all its data are made up.
          </Text>
        </VStack>
        <div className="choice wide-choice">
          <SegmentedControl label="Story" value={story.story.id} onChange={start}>
            {STORIES.map(({ id, name }) => (
              <SegmentedControlItem key={id} value={id} label={name} />
            ))}
          </SegmentedControl>
        </div>
        <div ref={ref} className="company">
          <Suspense fallback={<div className="company-map"><Skeleton height="100%" /></div>}>
            <CompanyMap playing={playing} chosen={tool} onChoose={choose} />
          </Suspense>
          <Controls playing={playing} />
          {tool ? (
            <ToolPanel tool={tool} onPlay={playing.play} onClose={() => onTool(null)} />
          ) : (
            <StepPanel playing={playing} />
          )}
        </div>
        <HStack gap={4} wrap="wrap">
          <span className="legend">
            <span className="company-key" />
            <Text color="secondary">Direct integration</Text>
          </span>
          <span className="legend">
            <span className="company-key" data-agent />
            <Text color="secondary">AI agent through MCP</Text>
          </span>
        </HStack>
      </VStack>
    </section>
  );
}

function Controls({ playing }: { playing: Playing }) {
  const { story, index, isPlaying, isLast, show, play, pause } = playing;
  const isOver = isLast && !isPlaying;
  const [label, icon] = isPlaying
    ? ["Pause the story", Pause]
    : isOver
      ? ["Play the story again", RotateCcw]
      : ["Play the story", Play];
  return (
    <div className="company-controls">
      <HStack gap={1} vAlign="center">
        <IconButton
          variant="ghost"
          label="Previous step"
          tooltip="Previous step"
          icon={<Icon icon={ChevronLeft} />}
          isDisabled={index === 0}
          onClick={() => show(index - 1)}
        />
        <IconButton
          label={label}
          tooltip={label}
          icon={<Icon icon={icon} />}
          onClick={() => (isPlaying ? pause() : play(story, isOver ? 0 : index))}
        />
        <IconButton
          variant="ghost"
          label="Next step"
          tooltip="Next step"
          icon={<Icon icon={ChevronRight} />}
          isDisabled={isLast}
          onClick={() => show(index + 1)}
        />
      </HStack>
      <ol className="company-steps">
        {story.steps.map((step: Story["steps"][number], number) => (
          <li key={number}>
            <button
              type="button"
              aria-label={`Step ${number + 1}: ${SERVICES[step.from].name} to ${SERVICES[step.to].name}`}
              aria-current={number === index ? "step" : undefined}
              data-past={number < index || undefined}
              onClick={() => show(number)}
            />
          </li>
        ))}
      </ol>
      <Text color="secondary" className="company-intro">
        {story.intro}
      </Text>
    </div>
  );
}
