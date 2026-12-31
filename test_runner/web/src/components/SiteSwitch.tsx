import { Selector } from "@astryxdesign/core/Selector";

import type { SiteName } from "../api/client";
import { useSite } from "../api/site";
import { SITE_OPTIONS } from "../kinds/kind";
import { useLanguage } from "../language/Language";

const ALL = "all";

/** Chooses the site that the whole website is about. */
export function SiteSwitch({ width }: { width: number | string }) {
  const { site, choose } = useSite();
  const { shell } = useLanguage().texts;
  return (
    <Selector
      label={shell.website}
      isLabelHidden
      size="sm"
      width={width}
      options={[{ value: ALL, label: shell.allSites }, ...SITE_OPTIONS]}
      value={site || ALL}
      onChange={(value) => choose(value === ALL ? "" : (value as SiteName))}
    />
  );
}
