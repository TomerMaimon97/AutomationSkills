import { Heading } from "@astryxdesign/core/Heading";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { useCallback, useState } from "react";

import { useSite } from "../api/site";
import { useLanguage } from "../language/Language";
import type { FinishedLaunch } from "../launcher/finished";
import type { Launch, Settings } from "../launcher/launch";
import { LaunchForm, startingSettings } from "../launcher/LaunchForm";
import { LaunchSummary } from "../launcher/LaunchSummary";
import { LiveLoad } from "../launcher/LiveLoad";
import { LiveRun } from "../launcher/LiveRun";
import type { LoadLaunch } from "../launcher/loadRun";
import { LoadSummary } from "../launcher/LoadSummary";
import type { Slot } from "../launcher/schedule";

/** Sets up a launch, plays it and offers its reports. No test is started anywhere. */
export function LauncherPage() {
  const { site } = useSite();
  const { launcher } = useLanguage().texts;
  const [launch, setLaunch] = useState<Launch | LoadLaunch>();
  const [finished, setFinished] = useState<FinishedLaunch | LoadLaunch>();
  const [last, setLast] = useState<Settings>();

  const finish = useCallback(
    (slots: Slot[], length: number) => {
      if (launch && !("kind" in launch)) setFinished({ ...launch, slots, length });
    },
    [launch],
  );
  const start = (next: Launch | LoadLaunch) => {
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
        <Heading level={1}>{launcher.title}</Heading>
        <Text color="secondary">{launcher.demo}.</Text>
      </VStack>
      {finished && "kind" in finished ? (
        <LoadSummary launch={finished} onAgain={again} />
      ) : finished ? (
        <LaunchSummary launch={finished} onAgain={again} />
      ) : launch && "kind" in launch ? (
        <LiveLoad launch={launch} onFinish={setFinished} />
      ) : launch ? (
        <LiveRun launch={launch} onFinish={finish} />
      ) : (
        <LaunchForm key={site} initial={initial} onLaunch={start} />
      )}
    </VStack>
  );
}
