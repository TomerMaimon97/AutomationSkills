import { Button } from "@astryxdesign/core/Button";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { VStack } from "@astryxdesign/core/VStack";
import { Download, RotateCcw } from "lucide-react";
import { useState } from "react";

import { Problem } from "../components/Problem";
import { save } from "./download";
import type { Settings } from "./launch";

export interface Report {
  /** Also the name of its file, in lower case. */
  name: string;
  make: () => Promise<string>;
}

interface ReportButtonsProps {
  /** The first is the main one. */
  reports: Report[];
  settings: Settings;
  onAgain: () => void;
}

/** Downloads the reports of a launch, or starts another one. */
export function ReportButtons({ reports, settings, onAgain }: ReportButtonsProps) {
  const [error, setError] = useState<Error>();
  const download = async ({ name, make }: Report) => {
    setError(undefined);
    const file = name.toLowerCase().replaceAll(" ", "-");
    try {
      save(`${file}-${settings.site}-${settings.environment}.html`, await make());
    } catch (problem) {
      setError(problem as Error);
    }
  };
  return (
    <VStack gap={3}>
      <HStack gap={2} wrap="wrap">
        {reports.map((report, index) => (
          <Button
            key={report.name}
            label={report.name}
            variant={index === 0 ? "primary" : undefined}
            icon={<Icon icon={Download} size="sm" color="inherit" />}
            clickAction={() => download(report)}
          />
        ))}
        <Button
          label="Launch again"
          variant="ghost"
          icon={<Icon icon={RotateCcw} size="sm" color="inherit" />}
          onClick={onAgain}
        />
      </HStack>
      {error && <Problem title="The report could not be made" error={error} />}
    </VStack>
  );
}
