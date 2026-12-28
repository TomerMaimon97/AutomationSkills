import { Heading } from "@astryxdesign/core/Heading";
import { Link } from "@astryxdesign/core/Link";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";

import type { PageSummary, ResultStatus, RunList, RunSummary } from "../api/client";
import { useSite } from "../api/site";
import { useLoaded } from "../api/useLoaded";
import { Problem } from "../components/Problem";
import { Counts } from "../components/Result";
import { label } from "../components/Value";
import { SITES, words } from "../kinds/kind";
import { moment, target } from "../kinds/runs";

const MOST_RUNS = 8;
/** Red never touches green, which some people cannot tell apart. The words say it as well. */
const BAR_ORDER: ResultStatus[] = ["passed", "known_defect", "skipped", "broken", "failed"];

type Totals = Pick<PageSummary, "cases" | "automated" | "open_bugs">;

function add(pages: PageSummary[]): Totals {
  const sum = (field: keyof Totals) => pages.reduce((total, page) => total + page[field], 0);
  return { cases: sum("cases"), automated: sum("automated"), open_bugs: sum("open_bugs") };
}

function counted(number: number, one: string): string {
  return `${number} ${one}${number === 1 ? "" : "s"}`;
}

/** What is tested on the chosen site, and how its latest runs ended. */
export function DashboardPage() {
  const { site, onSite } = useSite();
  const summary = useLoaded<PageSummary[]>("/api/dashboard");
  const runs = useLoaded<RunList>(onSite("/api/runs"));
  const error = summary.error ?? runs.error;
  const pages = summary.data?.filter((page) => !site || page.site === site);
  return (
    <VStack gap={6}>
      <VStack gap={1}>
        <Heading level={1}>Dashboard</Heading>
        <Text color="secondary">What we test on each site, and how the latest runs ended.</Text>
      </VStack>
      {error && (
        <Problem
          title="The dashboard could not be loaded"
          error={error}
          action={{
            label: "Try again",
            onClick: () => {
              summary.reload();
              runs.reload();
            },
          }}
        />
      )}
      {!error && !(pages && runs.data) && <Skeleton height={320} />}
      {!error && pages && runs.data && (
        <>
          <Figures pages={pages} run={runs.data.items[0]} />
          <div className="dashboard">
            <LatestRuns runs={runs.data.items.slice(0, MOST_RUNS)} />
            <Coverage pages={pages} />
          </div>
        </>
      )}
    </VStack>
  );
}

function Figures({ pages, run }: { pages: PageSummary[]; run: RunSummary | undefined }) {
  const { onSite } = useSite();
  const { cases, automated, open_bugs } = add(pages);
  const withBugs = pages.filter((page) => page.open_bugs > 0).length;
  const results = Object.values(run?.counts ?? {}).reduce((sum, count) => sum + count, 0);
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
        value={cases ? `${Math.round((100 * automated) / cases)}%` : "None"}
        note={`${automated} of ${counted(cases, "case")}`}
      />
      <Figure
        name="Open bugs"
        value={String(open_bugs)}
        href={onSite("/bugs")}
        note={`On ${counted(withBugs, "page")}`}
      />
      <Figure
        name="Passed in the latest run"
        value={run ? `${run.counts.passed ?? 0} of ${results}` : "No runs"}
        {...(run && { href: `/runs/${run.id}` })}
        note={run ? `${target(run)}, ${moment(run.started_at)}` : "None uploaded yet"}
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
            {value}
          </Link>
        ) : (
          value
        )}
      </dd>
      <dd>
        <Text color="secondary">{note}</Text>
      </dd>
    </div>
  );
}

function LatestRuns({ runs }: { runs: RunSummary[] }) {
  const { onSite } = useSite();
  return (
    <section>
      <VStack gap={2}>
        <Heading level={2}>Latest runs</Heading>
        <ul className="results">
          {runs.map((run) => (
            <li key={run.id} className="run">
              <VStack gap={0}>
                <Link color="primary" weight="medium" href={`/runs/${run.id}`}>
                  {moment(run.started_at)}
                </Link>
                <Text color="secondary">{target(run)}</Text>
              </VStack>
              <VStack gap={2}>
                <div className="bar" aria-hidden="true">
                  {BAR_ORDER.map((status) => {
                    const count = run.counts[status];
                    return count ? (
                      <span
                        key={status}
                        data-status={status}
                        title={`${count} ${words(status).toLowerCase()}`}
                        style={{ flexGrow: count }}
                      />
                    ) : null;
                  })}
                </div>
                <Counts run={run} />
              </VStack>
            </li>
          ))}
          {runs.length === 0 && (
            <li>
              <Text color="secondary">
                No runs yet. They appear here once the results of a test run are uploaded.
              </Text>
            </li>
          )}
        </ul>
        {runs.length > 0 && <Link href={onSite("/runs")}>All test runs</Link>}
      </VStack>
    </section>
  );
}

/** The sites, or the pages of the chosen site, with the most cases first. */
function Coverage({ pages }: { pages: PageSummary[] }) {
  const { site } = useSite();
  const rows = site
    ? pages.map((page) => ({
        name: words(page.page),
        href: `/cases?${new URLSearchParams({ site, page_name: page.page })}`,
        ...add([page]),
      }))
    : SITES.map(({ value }) => ({
        name: label(value, SITES),
        href: `/?${new URLSearchParams({ site: value })}`,
        ...add(pages.filter((page) => page.site === value)),
      }));
  rows.sort((one, other) => other.cases - one.cases);
  return (
    <section>
      <VStack gap={2}>
        <Heading level={2}>{site ? "Automated per page" : "Automated per site"}</Heading>
        <ul className="results">
          {rows.map(({ name, href, cases, automated, open_bugs }) => (
            <li key={name} className="coverage">
              <Link color="primary" weight="medium" href={href}>
                {name}
              </Link>
              <Text hasTabularNumbers>
                {automated} of {counted(cases, "case")}
              </Text>
              <div className="bar" aria-hidden="true">
                <span data-status="automated" style={{ flexGrow: automated }} />
                <span style={{ flexGrow: cases - automated }} />
              </div>
              <Text color="secondary" hasTabularNumbers>
                {open_bugs ? counted(open_bugs, "open bug") : "No open bugs"}
              </Text>
            </li>
          ))}
          {rows.length === 0 && (
            <li>
              <Text color="secondary">This site has no test cases yet.</Text>
            </li>
          )}
        </ul>
      </VStack>
    </section>
  );
}
