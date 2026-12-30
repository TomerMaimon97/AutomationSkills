import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";

import type { PageSummary, RunSummary } from "../api/client";
import { useSite } from "../api/site";
import { CountUp } from "../components/CountUp";
import { counted } from "../kinds/kind";
import { resultCount, runTime, target } from "../kinds/runs";
import { add, automatedShare } from "./totals";

/** The four numbers that matter most. */
export function Figures({ pages, runs }: { pages: PageSummary[]; runs: RunSummary[] }) {
  const run = runs[0];
  const { onSite } = useSite();
  const totals = add(pages);
  const { cases, automated, open_bugs } = totals;
  const withBugs = pages.filter((page) => page.open_bugs > 0).length;
  return (
    <dl className="figures">
      <Figure
        name="Test cases"
        value={String(cases)}
        href={onSite("/cases")}
        note={`On ${counted(pages.filter((page) => page.cases > 0).length, "page")}`}
      />
      <Figure
        name="Automated"
        value={cases ? `${automatedShare(totals)}%` : "None"}
        note={`${automated} of ${counted(cases, "case")}`}
      />
      <Figure
        name="Open bugs"
        value={String(open_bugs)}
        href={onSite("/bugs")}
        note={`On ${counted(withBugs, "page")}`}
      />
      <Figure
        name="Tests in the latest run"
        value={run ? String(resultCount(run)) : "No runs"}
        {...(run && { href: `/runs/${run.id}` })}
        note={run ? `${target(run)}, in ${runTime(run)}` : "None uploaded yet"}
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
