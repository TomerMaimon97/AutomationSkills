import { Heading } from "@astryxdesign/core/Heading";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { useCallback, useState } from "react";

import { useSite } from "../api/site";
import { DEMO, type FinishedLaunch } from "../launcher/finished";
import type { Launch, Settings } from "../launcher/launch";
import { LaunchForm, startingSettings } from "../launcher/LaunchForm";
import { LaunchSummary } from "../launcher/LaunchSummary";
import { LiveRun } from "../launcher/LiveRun";
import type { Slot } from "../launcher/schedule";

/** Sets up a launch, plays it and offers its reports. No test is started anywhere. */
export function LauncherPage() {
  const { site } = useSite();
  const [launch, setLaunch] = useState<Launch>();
  const [finished, setFinished] = useState<FinishedLaunch>();
  const [last, setLast] = useState<Settings>();

  const finish = useCallback(
    (slots: Slot[], length: number) => {
      if (launch) setFinished({ ...launch, slots, length });
    },
    [launch],
  );
  const start = (next: Launch) => {
    setLast(next.settings);
    setLaunch(next);
  };
  const again = () => {
    setLaunch(undefined);
    setFinished(undefined);
  };
  // The choices of the last launch stay, unless another site was chosen in the header since.
  const initial = last && (!site || site === last.site) ? last : startingSettings(site);

  return (
    <VStack gap={6}>
      <VStack gap={1}>
        <Heading level={1}>Launcher</Heading>
        <Text color="secondary">{DEMO}.</Text>
      </VStack>
      {finished ? (
        <LaunchSummary launch={finished} onAgain={again} />
      ) : launch ? (
        <LiveRun launch={launch} onFinish={finish} />
      ) : (
        <LaunchForm key={site} initial={initial} onLaunch={start} />
      )}
    </VStack>
  );
}
