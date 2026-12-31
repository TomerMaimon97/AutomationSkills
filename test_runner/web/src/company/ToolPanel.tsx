import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { IconButton } from "@astryxdesign/core/IconButton";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { Play, X } from "lucide-react";

import { useLanguage } from "../language/Language";
import { service, type ToolId } from "./services";
import { STORIES, type Story } from "./stories";

interface Props {
  tool: ToolId;
  onPlay: (story: Story, index: number) => void;
  onClose: () => void;
}

/** What one tool does, whom it works with, and the stories in which it appears. */
export function ToolPanel({ tool, onPlay, onClose }: Props) {
  const { texts } = useLanguage();
  const { company } = texts;
  const { name, text, server, href } = service(tool, texts);
  const steps = STORIES.flatMap((story) => story.steps);
  const names = (tools: ToolId[]) =>
    [...new Set(tools)].map((id) => service(id, texts).name).join(", ") || company.nothingHere;
  const sources = names(steps.filter(({ to }) => to === tool).map(({ from }) => from));
  const targets = names(steps.filter(({ from }) => from === tool).map(({ to }) => to));
  const stories = STORIES.map((story) => ({
    story,
    index: story.steps.findIndex(({ from, to }) => from === tool || to === tool),
  })).filter(({ index }) => index >= 0);
  return (
    <div className="company-panel" aria-live="polite">
      <VStack gap={2}>
        <HStack gap={2} hAlign="between" vAlign="start">
          <Heading level={3}>{name}</Heading>
          <IconButton
            size="sm"
            variant="ghost"
            label={company.back}
            tooltip={company.back}
            icon={<Icon icon={X} size="sm" />}
            onClick={onClose}
          />
        </HStack>
        <Text as="p">{text}</Text>
        {href ? (
          <Link href={href} isExternalLink>
            {server}
          </Link>
        ) : (
          server && <Text color="secondary">{company.notSwitchedOn(server)}</Text>
        )}
      </VStack>
      <VStack gap={3}>
        <dl className="company-ends">
          <dt>{company.hearsFrom}</dt>
          <dd>{sources}</dd>
          <dt>{company.passesOnTo}</dt>
          <dd>{targets}</dd>
        </dl>
        <HStack gap={2} wrap="wrap">
          {stories.map(({ story, index }) => (
            <Button
              key={story.id}
              size="sm"
              label={company.playFrom(company.stories[story.id].name, name)}
              icon={<Icon icon={Play} size="sm" color="inherit" />}
              onClick={() => onPlay(story, index)}
            >
              {company.stories[story.id].name}
            </Button>
          ))}
        </HStack>
      </VStack>
    </div>
  );
}
