import { Link } from "@astryxdesign/core/Link";
import { SegmentedControl, SegmentedControlItem } from "@astryxdesign/core/SegmentedControl";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { startTransition, useState, ViewTransition } from "react";

import type { BugContent, PageSummary, StoredRecord } from "../api/client";
import { useSite } from "../api/site";
import { useAll } from "../api/useAll";
import { Bar } from "../components/Bar";
import { label } from "../components/Value";
import { SOURCES } from "../kinds/bugs";
import { counted, SITES, words } from "../kinds/kind";
import { Section } from "./Section";

const MOST_PAGES = 8;
const ALL = "all";
const OPEN = ["open", "in_progress"];

type PageBugs = Pick<PageSummary, "site" | "page" | "open_bugs">;

function perPage(bugs: BugContent[]): PageBugs[] {
  const pages = new Map<string, PageBugs>();
  for (const { site, page } of bugs) {
    const key = `${site} ${page}`;
    pages.set(key, { site, page, open_bugs: (pages.get(key)?.open_bugs ?? 0) + 1 });
  }
  return [...pages.values()];
}

/** Where the open bugs are: in which part of the sites, and on which pages. */
export function Bugs({ pages }: { pages: PageSummary[] }) {
  const { site, onSite } = useSite();
  const { items } = useAll<StoredRecord<BugContent>>(onSite("/api/bugs"));
  const [chosen, setChosen] = useState(ALL);
  const open = (items ?? [])
    .map(({ content }) => content)
    .filter(({ status, archived }) => OPEN.includes(status) && !archived);
  const sources = SOURCES.map((source) => ({
    ...source,
    count: open.filter((bug) => bug.source === source.value).length,
  })).filter(({ count }) => count > 0);
  // Another site may have no bug of the chosen source.
  const source = sources.some(({ value }) => value === chosen) ? chosen : ALL;
  const rows = (
    source === ALL ? pages : perPage(open.filter((bug) => bug.source === source))
  )
    .filter((page) => page.open_bugs > 0)
    .sort((one, other) => other.open_bugs - one.open_bugs || one.page.localeCompare(other.page));
  const most = rows[0]?.open_bugs ?? 1;
  const choose = (value: string) => startTransition(() => setChosen(value));
  return (
    <Section
      id="bugs"
      title="Where the bugs are"
      text="Real defects found while testing, by the part of the site at fault and by page."
    >
      {sources.length > 0 && (
        <VStack gap={3}>
          <div className="split">
            <Bar>
              {sources.map(({ value, count }) => (
                <span
                  key={value}
                  data-source={value}
                  data-dim={(source !== ALL && source !== value) || undefined}
                  style={{ flexGrow: count }}
                  onClick={() => choose(value === source ? ALL : value)}
                />
              ))}
            </Bar>
          </div>
          <div className="choice wide-choice">
            <SegmentedControl label="Part of the site at fault" value={source} onChange={choose}>
              <SegmentedControlItem value={ALL} label={`All ${open.length}`} />
              {sources.map(({ value, label: name, count }) => (
                <SegmentedControlItem
                  key={value}
                  value={value}
                  label={`${name} ${count}`}
                  icon={<span className="swatch" data-source={value} />}
                />
              ))}
            </SegmentedControl>
          </div>
        </VStack>
      )}
      <ul className="bug-rows">
        {rows.slice(0, MOST_PAGES).map(({ site: of, page, open_bugs }) => (
          <ViewTransition key={`${of} ${page}`} default="glide">
            <li className="bugs-row">
              <VStack gap={0}>
                <Link
                  color="primary"
                  weight="medium"
                  href={`/bugs?${new URLSearchParams({
                    site: of,
                    page_name: page,
                    ...(source !== ALL && { source }),
                  })}`}
                >
                  {words(page)}
                </Link>
                {!site && <Text color="secondary">{label(of, SITES)}</Text>}
              </VStack>
              <Bar>
                <span data-source={source} style={{ flexGrow: open_bugs }} />
                <span style={{ flexGrow: most - open_bugs }} />
              </Bar>
              <Text hasTabularNumbers>{open_bugs}</Text>
            </li>
          </ViewTransition>
        ))}
      </ul>
      {rows.length === 0 && <Text color="secondary">No open bugs.</Text>}
      {rows.length > MOST_PAGES && (
        <Link href={onSite("/bugs")}>{`${counted(rows.length - MOST_PAGES, "more page")} with bugs`}</Link>
      )}
    </Section>
  );
}
