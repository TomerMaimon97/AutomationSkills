import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";

import { useSite } from "../api/site";
import { REPOSITORY } from "../repository";

/** What this website is. */
export function Introduction() {
  const { onSite } = useSite();
  return (
    <VStack gap={5}>
      <Heading level={1} className="headline" textWrap="balance">
        Tomer’s test automation, on display
      </Heading>
      <Text as="p" type="large" weight="normal" className="intro">
        Tomer Maimon is a test automation and infrastructure engineer. This website shows Tomer’s own
        project at work: tests that use real web shops as a careful customer would, the bugs they
        find, and the code behind them.
      </Text>
      <HStack gap={2} wrap="wrap">
        <Button label="See the code on GitHub" variant="primary" href={REPOSITORY} />
        <Button label="Watch a demo launch" href={onSite("/launcher")} />
        <Button label="About Tomer" href={onSite("/about")} />
      </HStack>
    </VStack>
  );
}
