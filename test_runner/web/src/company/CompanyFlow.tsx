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
import { useLanguage } from "../language/Language";
import "./company.css";
import { service, type ToolId } from "./services";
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
  const { company, common } = useLanguage().texts;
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
              {company.title}
            </Heading>
            <Token size="sm" label={common.demo} />
          </HStack>
          <Text as="p" color="secondary" className="intro">
            {company.intro}
          </Text>
        </VStack>
        <div className="choice wide-choice">
          <SegmentedControl label={company.story} value={story.story.id} onChange={start}>
            {STORIES.map(({ id }) => (
              <SegmentedControlItem key={id} value={id} label={company.stories[id].name} />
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
            <Text color="secondary">{company.direct}</Text>
          </span>
          <span className="legend">
            <span className="company-key" data-agent />
            <Text color="secondary">{company.throughMcp}</Text>
          </span>
        </HStack>
      </VStack>
    </section>
  );
}

function Controls({ playing }: { playing: Playing }) {
  const { story, index, isPlaying, isLast, show, play, pause } = playing;
  const { texts } = useLanguage();
  const { company } = texts;
  const isOver = isLast && !isPlaying;
  const [label, icon] = isPlaying
    ? [company.pause, Pause]
    : isOver
      ? [company.playAgain, RotateCcw]
      : [company.play, Play];
  return (
    <div className="company-controls">
      <HStack gap={1} vAlign="center">
        <IconButton
          variant="ghost"
          label={company.previous}
          tooltip={company.previous}
          icon={<Icon icon={ChevronLeft} className="next" />}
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
          label={company.next}
          tooltip={company.next}
          icon={<Icon icon={ChevronRight} className="next" />}
          isDisabled={isLast}
          onClick={() => show(index + 1)}
        />
      </HStack>
      <ol className="company-steps">
        {story.steps.map((step: Story["steps"][number], number) => (
          <li key={number}>
            <button
              type="button"
              aria-label={company.stepBetween(
                number + 1,
                service(step.from, texts).name,
                service(step.to, texts).name,
              )}
              aria-current={number === index ? "step" : undefined}
              data-past={number < index || undefined}
              onClick={() => show(number)}
            />
          </li>
        ))}
      </ol>
      <Text color="secondary" className="company-intro">
        {company.stories[story.id].intro}
      </Text>
    </div>
  );
}
