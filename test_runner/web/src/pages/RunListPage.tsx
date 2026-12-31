import { Button } from "@astryxdesign/core/Button";
import { EmptyState } from "@astryxdesign/core/EmptyState";
import { Icon } from "@astryxdesign/core/Icon";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Link } from "@astryxdesign/core/Link";
import { Pagination } from "@astryxdesign/core/Pagination";
import { Selector } from "@astryxdesign/core/Selector";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { pixel, proportional, Table } from "@astryxdesign/core/Table";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { CirclePlay, SearchX } from "lucide-react";

import type { RunList, RunSummary } from "../api/client";
import { useFilters } from "../api/useFilters";
import { useLoaded } from "../api/useLoaded";
import { Problem } from "../components/Problem";
import { Counts } from "../components/Result";
import { options } from "../kinds/kind";
import { RUN_FILTERS, runTime, target, version } from "../kinds/runs";
import { useLanguage } from "../language/Language";

type Row = RunSummary & Record<string, unknown>;

/** Every finished run, newest first. The filters and the page are part of the address. */
export function RunListPage() {
  const language = useLanguage();
  const { texts, format } = language;
  const { runs } = texts;
  const { params, change, clear } = useFilters();
  const { data, error, reload } = useLoaded<RunList>(`/api/runs?${params}`);
  const isFiltered = RUN_FILTERS.some(({ name }) => params.has(name));

  return (
    <VStack gap={5}>
      <VStack gap={1}>
        <Heading level={1}>{runs.title}</Heading>
        <Text color="secondary">{runs.intro}</Text>
      </VStack>
      <HStack gap={3} wrap="wrap" vAlign="end">
        {RUN_FILTERS.map((filter) => (
          <Selector
            key={filter.name}
            label={runs[filter.name]}
            options={options(filter.options, texts)}
            placeholder={texts.common.all}
            hasClear
            width={160}
            value={params.get(filter.name)}
            onChange={(value) => change(filter.name, value)}
          />
        ))}
      </HStack>
      {error && (
        <Problem
          title={runs.notLoaded}
          error={error}
          action={{ label: texts.actions.tryAgain, onClick: reload }}
        />
      )}
      {!data && !error && <Skeleton height={320} />}
      {data && !error && (
        <VStack gap={3}>
          <div role="status">
            <Text color="secondary" hasTabularNumbers>
              {runs.counted(data.total)}
            </Text>
          </div>
          <div className="register">
            <Table<Row>
              data={data.items as Row[]}
              idKey="id"
              hasHover
              density="compact"
              emptyState={
                <EmptyState
                  headingLevel={2}
                  icon={<Icon icon={isFiltered ? SearchX : CirclePlay} size="lg" />}
                  title={isFiltered ? runs.nothingMatches : runs.noneYet}
                  description={isFiltered ? runs.tryOther : runs.appearHere}
                  actions={
                    isFiltered && <Button label={texts.actions.clearFilters} onClick={clear} />
                  }
                />
              }
              columns={[
                {
                  key: "started_at",
                  header: runs.started,
                  width: pixel(176),
                  renderCell: (run) => (
                    <Link color="primary" weight="medium" href={`/runs/${run.id}`}>
                      {format.moment(run.started_at)}
                    </Link>
                  ),
                },
                {
                  key: "site",
                  header: runs.site,
                  width: pixel(208),
                  renderCell: (run) => target(run, language),
                },
                {
                  key: "counts",
                  header: runs.results,
                  width: proportional(1, { minWidth: 260 }),
                  renderCell: (run) => <Counts run={run} />,
                },
                {
                  key: "finished_at",
                  header: runs.time,
                  width: pixel(112),
                  renderCell: (run) => <Text hasTabularNumbers>{runTime(run, language)}</Text>,
                },
                {
                  key: "commit",
                  header: runs.version,
                  width: pixel(168),
                  renderCell: (run) => (
                    <Text type={run.commit ? "code" : "body"} color="secondary">
                      {version(run.commit, language)}
                    </Text>
                  ),
                },
              ]}
            />
          </div>
          {data.total > data.page_size && (
            <Pagination
              page={data.page}
              totalItems={data.total}
              pageSize={data.page_size}
              onChange={(page) => change("page", String(page))}
            />
          )}
        </VStack>
      )}
    </VStack>
  );
}
