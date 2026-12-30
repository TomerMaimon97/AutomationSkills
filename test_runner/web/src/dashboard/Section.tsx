import { Heading } from "@astryxdesign/core/Heading";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import type { ReactNode } from "react";

interface SectionProps {
  id: string;
  title: string;
  text: string;
  children: ReactNode;
}

/** One part of the story of the dashboard. The menu scrolls to its ID. */
export function Section({ id, title, text, children }: SectionProps) {
  return (
    <section id={id} className="story-section" tabIndex={-1} aria-labelledby={`${id}-title`}>
      <VStack gap={6}>
        <VStack gap={1}>
          <Heading level={2} id={`${id}-title`} className="story-title">
            {title}
          </Heading>
          <Text as="p" color="secondary" className="intro">
            {text}
          </Text>
        </VStack>
        <div className="panel">{children}</div>
      </VStack>
    </section>
  );
}
