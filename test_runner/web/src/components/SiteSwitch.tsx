import { SegmentedControl, SegmentedControlItem } from "@astryxdesign/core/SegmentedControl";

import { useSite } from "../api/site";
import { useFilters } from "../api/useFilters";
import { SITES } from "../kinds/kind";

const ALL = "all";

/** Chooses the site that the dashboard and the lists are about. */
export function SiteSwitch() {
  const { site, canChoose } = useSite();
  const { change } = useFilters();
  if (!canChoose) return null;
  return (
    <div className="site-switch">
      <SegmentedControl
        label="Site"
        size="sm"
        value={site || ALL}
        onChange={(value) => change("site", value === ALL ? null : value)}
      >
        <SegmentedControlItem value={ALL} label="All sites" />
        {SITES.map(({ value, label }) => (
          <SegmentedControlItem key={value} value={value} label={label} />
        ))}
      </SegmentedControl>
    </div>
  );
}
