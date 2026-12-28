import { Heading } from "@astryxdesign/core/Heading";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";

import type { PageSummary } from "../api/client";
import { useSite } from "../api/site";
import { SITES, words } from "../kinds/kind";
import { label } from "./Value";

const MOST_PAGES = 8;

/** The pages with the most open bugs. */
export function BugsChart({ pages }: { pages: PageSummary[] }) {
  const { site } = useSite();
  const rows = pages
    .filter((page) => page.open_bugs > 0)
    .sort((one, other) => other.open_bugs - one.open_bugs)
    .slice(0, MOST_PAGES);
  const most = rows[0]?.open_bugs ?? 1;
  return (
    <section>
      <VStack gap={2}>
        <Heading level={2}>Open bugs per page</Heading>
        <ul className="results">
          {rows.map((page) => (
            <li key={`${page.site} ${page.page}`} className="bugs-row">
              <VStack gap={0}>
                <Link
                  color="primary"
                  weight="medium"
                  href={`/bugs?${new URLSearchParams({ site: page.site, page_name: page.page })}`}
                >
                  {words(page.page)}
                </Link>
                {!site && <Text color="secondary">{label(page.site, SITES)}</Text>}
              </VStack>
              <div className="bar" aria-hidden="true">
                <span data-status="open" style={{ flexGrow: page.open_bugs }} />
                <span style={{ flexGrow: most - page.open_bugs }} />
              </div>
              <Text hasTabularNumbers>{page.open_bugs}</Text>
            </li>
          ))}
          {rows.length === 0 && (
            <li>
              <Text color="secondary">No open bugs.</Text>
            </li>
          )}
        </ul>
      </VStack>
    </section>
  );
}
