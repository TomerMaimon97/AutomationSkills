import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import type { CSSProperties } from "react";

import type { PageSummary } from "../api/client";
import { useSite } from "../api/site";
import { useSeen } from "../components/useSeen";
import { label } from "../components/Value";
import { counted, SITES, words } from "../kinds/kind";
import { Section } from "./Section";
import { add, automatedShare } from "./totals";

/** The sites, or the pages of the chosen site, as tiles filled to their automated share. */
export function Coverage({ pages }: { pages: PageSummary[] }) {
  const { site } = useSite();
  const { ref, isSeen } = useSeen<HTMLUListElement>();
  const tiles = site
    ? pages.map((page) => ({
        name: words(page.page),
        href: `/cases?${new URLSearchParams({ site, page_name: page.page })}`,
        totals: add([page]),
      }))
    : SITES.map(({ value }) => ({
        name: label(value, SITES),
        href: `/?${new URLSearchParams({ site: value })}`,
        totals: add(pages.filter((page) => page.site === value)),
      }));
  tiles.sort((one, other) => other.totals.cases - one.totals.cases);
  return (
    <Section
      id="coverage"
      title="What the tests cover"
      text={
        site
          ? "The fuller a page, the more of its cases are automated. Choose one to see its cases."
          : "The fuller a site, the more of its cases are automated. Choose one to see its pages."
      }
    >
      {tiles.length === 0 ? (
        <Text color="secondary">This site has no test cases yet.</Text>
      ) : (
        <ul ref={ref} className="tiles" data-seen={isSeen || undefined}>
          {tiles.map(({ name, href, totals }, index) => {
            const share = automatedShare(totals);
            return (
              <li
                key={name}
                className="coverage"
                style={{ "--share": `${share}%`, "--row": index } as CSSProperties}
              >
                <Link color="primary" weight="medium" href={href}>
                  {name}
                </Link>
                <span className="coverage-share">{totals.cases ? `${share}%` : "–"}</span>
                <Text hasTabularNumbers>
                  {totals.automated} of {counted(totals.cases, "case")}
                </Text>
                <Text hasTabularNumbers>
                  {totals.open_bugs ? counted(totals.open_bugs, "open bug") : "No open bugs"}
                </Text>
              </li>
            );
          })}
        </ul>
      )}
    </Section>
  );
}
