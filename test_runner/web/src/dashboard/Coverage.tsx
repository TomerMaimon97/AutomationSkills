import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import type { CSSProperties } from "react";

import type { PageSummary } from "../api/client";
import { useSite } from "../api/site";
import { useSeen } from "../components/useSeen";
import { nameOf, SITES, words } from "../kinds/kind";
import { useLanguage } from "../language/Language";
import { Section } from "./Section";
import { add, automatedShare } from "./totals";

/** The sites, or the pages of the chosen site, as tiles filled to their automated share. */
export function Coverage({ pages }: { pages: PageSummary[] }) {
  const { site } = useSite();
  const { texts } = useLanguage();
  const { coverage, figures } = texts.dashboard;
  const { ref, isSeen } = useSeen<HTMLUListElement>();
  const tiles = site
    ? pages.map((page) => ({
        name: words(page.page),
        href: `/cases?${new URLSearchParams({ site, page_name: page.page })}`,
        totals: add([page]),
      }))
    : SITES.map((value) => ({
        name: nameOf(value),
        href: `/?${new URLSearchParams({ site: value })}`,
        totals: add(pages.filter((page) => page.site === value)),
      }));
  tiles.sort((one, other) => other.totals.cases - one.totals.cases);
  return (
    <Section
      id="coverage"
      title={coverage.title}
      text={site ? coverage.ofSite : coverage.ofAll}
    >
      {tiles.length === 0 ? (
        <Text color="secondary">{texts.common.noCasesOnSite}</Text>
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
                  {figures.ofCases(totals.automated, totals.cases)}
                </Text>
                <Text hasTabularNumbers>
                  {coverage.openBugs(totals.open_bugs)}
                </Text>
              </li>
            );
          })}
        </ul>
      )}
    </Section>
  );
}
