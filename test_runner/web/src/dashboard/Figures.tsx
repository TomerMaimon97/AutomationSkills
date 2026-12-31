import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";

import type { PageSummary, RunSummary } from "../api/client";
import { useSite } from "../api/site";
import { CountUp } from "../components/CountUp";
import { resultCount, runTime, target } from "../kinds/runs";
import { useLanguage } from "../language/Language";
import { add, automatedShare } from "./totals";

/** The four numbers that matter most. */
export function Figures({ pages, runs }: { pages: PageSummary[]; runs: RunSummary[] }) {
  const run = runs[0];
  const { onSite } = useSite();
  const language = useLanguage();
  const { figures } = language.texts.dashboard;
  const totals = add(pages);
  const { cases, automated, open_bugs } = totals;
  const withBugs = pages.filter((page) => page.open_bugs > 0).length;
  return (
    <dl className="figures">
      <Figure
        name={figures.cases}
        value={String(cases)}
        href={onSite("/cases")}
        note={figures.onPages(pages.filter((page) => page.cases > 0).length)}
      />
      <Figure
        name={figures.automated}
        value={cases ? `${automatedShare(totals)}%` : language.texts.common.none}
        note={figures.ofCases(automated, cases)}
      />
      <Figure
        name={figures.openBugs}
        value={String(open_bugs)}
        href={onSite("/bugs")}
        note={figures.onPages(withBugs)}
      />
      <Figure
        name={figures.latestRun}
        value={run ? String(resultCount(run)) : figures.noRuns}
        {...(run && { href: `/runs/${run.id}` })}
        note={run ? figures.runIn(target(run, language), runTime(run, language)) : figures.noneUploaded}
      />
    </dl>
  );
}

function Figure(props: { name: string; value: string; note: string; href?: string }) {
  const { name, value, note, href } = props;
  return (
    <div>
      <dt>{name}</dt>
      <dd className="figure">
        {href ? (
          <Link color="primary" href={href}>
            <CountUp text={value} />
          </Link>
        ) : (
          <CountUp text={value} />
        )}
      </dd>
      <dd>
        <Text color="secondary">{note}</Text>
      </dd>
    </div>
  );
}
