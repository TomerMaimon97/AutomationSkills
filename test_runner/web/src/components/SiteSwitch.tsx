import { Selector } from "@astryxdesign/core/Selector";

import type { SiteName } from "../api/client";
import { useSite } from "../api/site";
import { SITES } from "../kinds/kind";

const ALL = "all";
const OPTIONS = [{ value: ALL, label: "All sites" }, ...SITES];

/** Chooses the site that the whole website is about. */
export function SiteSwitch({ width }: { width: number | string }) {
  const { site, choose } = useSite();
  return (
    <Selector
      label="Website"
      isLabelHidden
      size="sm"
      width={width}
      options={OPTIONS}
      value={site || ALL}
      onChange={(value) => choose(value === ALL ? "" : (value as SiteName))}
    />
  );
}
