import { Icon } from "@astryxdesign/core/Icon";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import { ArrowRight, UserCheck } from "lucide-react";

import { SERVICES } from "./services";
import { KINDS } from "./stories";
import type { Playing } from "./useStory";

/** What happens in the current step, and what travels between its two tools. */
export function StepPanel({ playing }: { playing: Playing }) {
  const { story, index, step, isPlaying } = playing;
  const { from, to, by, text, approvedBy, item } = step;
  const { icon, name } = KINDS[item.kind];
  // One of the two is the agent, and it reaches the other through that one's server.
  const other = from === "agent" ? to : to === "agent" ? from : null;
  const server = other && SERVICES[other].server;
  return (
    // A screen reader would be interrupted at every step of a story that plays.
    <div className="company-panel" aria-live={isPlaying ? "off" : "polite"} aria-atomic="true">
      <VStack gap={2}>
        <Text color="secondary" hasTabularNumbers>
          Step {index + 1} of {story.steps.length}
        </Text>
        <p className="company-way">
          {SERVICES[from].name} <Icon icon={ArrowRight} size="sm" />
          <span className="company-hidden">to</span> {SERVICES[to].name}
        </p>
        <Text as="p">{text}</Text>
        <div className="company-tokens">
          <Token size="sm" label={by} />
          {server && <Token size="sm" label={`Through ${server}`} />}
          {approvedBy && (
            <Token
              size="sm"
              color="green"
              icon={<Icon icon={UserCheck} size="xsm" color="inherit" />}
              label={`Approved by ${approvedBy}`}
            />
          )}
        </div>
      </VStack>
      {/* The key lets what travels arrive again at every step. */}
      <div key={`${story.id} ${index}`} className="company-item" data-kind={item.kind}>
        <span className="company-kind">
          <Icon icon={icon} size="sm" color="inherit" />
          {name}
        </span>
        {item.kind === "call" ? (
          <code className="command">{item.title}</code>
        ) : (
          <Text weight="medium">{item.title}</Text>
        )}
        {item.lines.map((line) => (
          <Text key={line} color="secondary">
            {line}
          </Text>
        ))}
      </div>
    </div>
  );
}
