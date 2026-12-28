import { Button } from "@astryxdesign/core/Button";
import { EmptyState } from "@astryxdesign/core/EmptyState";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Link } from "@astryxdesign/core/Link";
import { Pagination } from "@astryxdesign/core/Pagination";
import { Selector } from "@astryxdesign/core/Selector";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { pixel, proportional, Table } from "@astryxdesign/core/Table";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { useSearchParams } from "react-router";

import type { RunList, RunSummary } from "../api/client";
import { useLoaded } from "../api/useLoaded";
import { Problem } from "../components/Problem";
import { Counts } from "../components/Result";
import { moment, RUN_FILTERS, runTime, target, version } from "../kinds/runs";

type Row = RunSummary & Record<string, unknown>;

/** Every finished run, newest first. The filters and the page are part of the address. */
export function RunListPage() {
  const [params, setParams] = useSearchParams();
  const { data, error, reload } = useLoaded<RunList>(`/api/runs?${params}`);
  const change = (name: string, value: string | null) => {
    const next = new URLSearchParams(params);
    if (value) next.set(name, value);
    else next.delete(name);
    if (name !== "page") next.delete("page");
    setParams(next, { replace: true });
  };
  const isFiltered = RUN_FILTERS.some(({ name }) => params.has(name));

  return (
    <VStack gap={5}>
      <VStack gap={1}>
        <Heading level={1}>Test runs</Heading>
        <Text color="secondary">What happened each time the automated tests ran.</Text>
      </VStack>
      <HStack gap={3} wrap="wrap" vAlign="end">
        {RUN_FILTERS.map((filter) => (
          <Selector
            key={filter.name}
            label={filter.label}
            options={filter.options}
            placeholder="All"
            hasClear
            width={160}
            value={params.get(filter.name)}
            onChange={(value) => change(filter.name, value)}
          />
        ))}
      </HStack>
      {error && (
        <Problem
          title="The runs could not be loaded"
          error={error}
          action={{ label: "Try again", onClick: reload }}
        />
      )}
      {!data && !error && <Skeleton height={320} />}
      {data && !error && (
        <VStack gap={3}>
          <div role="status">
            <Text color="secondary" hasTabularNumbers>
              {data.total === 1 ? "1 run" : `${data.total} runs`}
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
                  title={isFiltered ? "Nothing matches" : "No runs yet"}
                  description={
                    isFiltered
                      ? "Try fewer filters."
                      : "They appear here once the results of a test run are uploaded."
                  }
                  actions={
                    isFiltered && <Button label="Clear filters" onClick={() => setParams({})} />
                  }
                />
              }
              columns={[
                {
                  key: "started_at",
                  header: "Started",
                  width: pixel(176),
                  renderCell: (run) => (
                    <Link color="primary" weight="medium" href={`/runs/${run.id}`}>
                      {moment(run.started_at)}
                    </Link>
                  ),
                },
                {
                  key: "site",
                  header: "Site",
                  width: pixel(208),
                  renderCell: (run) => target(run),
                },
                {
                  key: "counts",
                  header: "Results",
                  width: proportional(1, { minWidth: 260 }),
                  renderCell: (run) => <Counts run={run} />,
                },
                {
                  key: "finished_at",
                  header: "Time",
                  width: pixel(112),
                  renderCell: (run) => <Text hasTabularNumbers>{runTime(run)}</Text>,
                },
                {
                  key: "commit",
                  header: "Version",
                  width: pixel(168),
                  renderCell: (run) => (
                    <Text type={run.commit ? "code" : "body"} color="secondary">
                      {version(run.commit)}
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
