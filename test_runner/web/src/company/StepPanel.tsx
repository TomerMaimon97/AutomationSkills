import { Icon } from "@astryxdesign/core/Icon";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import { ArrowRight, UserCheck } from "lucide-react";

import { useLanguage } from "../language/Language";
import { service } from "./services";
import { KINDS, stepTexts } from "./stories";
import type { Playing } from "./useStory";

/** What happens in the current step, and what travels between its two tools. */
export function StepPanel({ playing }: { playing: Playing }) {
  const { story, index, step, isPlaying } = playing;
  const { from, to, by, kind, approvedBy } = step;
  const { texts } = useLanguage();
  const { company } = texts;
  const { text, title, lines } = stepTexts(story, step, texts);
  // One of the two is the agent, and it reaches the other through that one's server.
  const other = from === "agent" ? to : to === "agent" ? from : null;
  const server = other && service(other, texts).server;
  return (
    // A screen reader would be interrupted at every step of a story that plays.
    <div className="company-panel" aria-live={isPlaying ? "off" : "polite"} aria-atomic="true">
      <VStack gap={2}>
        <Text color="secondary" hasTabularNumbers>
          {company.stepOf(index + 1, story.steps.length)}
        </Text>
        <p className="company-way">
          {service(from, texts).name} <Icon icon={ArrowRight} size="sm" className="next" />
          <span className="company-hidden">{company.to}</span> {service(to, texts).name}
        </p>
        <Text as="p">{text}</Text>
        <div className="company-tokens">
          <Token size="sm" label={company.who[by]} />
          {server && <Token size="sm" label={company.through(server)} />}
          {approvedBy && (
            <Token
              size="sm"
              color="green"
              icon={<Icon icon={UserCheck} size="xsm" color="inherit" />}
              label={company.approvedBy(company.who[approvedBy])}
            />
          )}
        </div>
      </VStack>
      {/* The key lets what travels arrive again at every step. */}
      <div key={`${story.id} ${index}`} className="company-item" data-kind={kind}>
        <span className="company-kind">
          <Icon icon={KINDS[kind]} size="sm" color="inherit" />
          {company.kinds[kind]}
        </span>
        {kind === "call" ? (
          <code className="command">{title}</code>
        ) : (
          <Text weight="medium">{title}</Text>
        )}
        {lines.map((line) => (
          <Text key={line} color="secondary">
            {line}
          </Text>
        ))}
      </div>
    </div>
  );
}
