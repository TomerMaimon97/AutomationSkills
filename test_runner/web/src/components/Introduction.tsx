import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";

import { useSite } from "../api/site";
import { useLanguage } from "../language/Language";
import { REPOSITORY } from "../repository";

/** What this website is. */
export function Introduction() {
  const { onSite } = useSite();
  const { introduction } = useLanguage().texts.dashboard;
  return (
    <VStack gap={5}>
      <Heading level={1} className="headline" textWrap="balance">
        {introduction.title}
      </Heading>
      <Text as="p" type="large" weight="normal" className="intro">
        {introduction.text}
      </Text>
      <HStack gap={2} wrap="wrap">
        <Button label={introduction.seeCode} variant="primary" href={REPOSITORY} />
        <Button label={introduction.watchLaunch} href={onSite("/launcher")} />
        <Button label={introduction.about} href={onSite("/about")} />
      </HStack>
    </VStack>
  );
}
