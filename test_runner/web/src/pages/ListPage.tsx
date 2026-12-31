import { Button } from "@astryxdesign/core/Button";
import { CheckboxInput } from "@astryxdesign/core/CheckboxInput";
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
import { TextInput } from "@astryxdesign/core/TextInput";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import { ClipboardList, SearchX } from "lucide-react";
import { useDeferredValue, useEffect, useState, ViewTransition } from "react";

import type { Content, RecordList, StoredRecord } from "../api/client";
import { remember } from "../api/knownTitles";
import { useSite } from "../api/site";
import { useFilters } from "../api/useFilters";
import { useLoaded } from "../api/useLoaded";
import { GlidingTitle } from "../components/GlidingTitle";
import { Problem } from "../components/Problem";
import { Cell } from "../components/Value";
import { VisitorNote } from "../components/VisitorNote";
import { options, type Kind } from "../kinds/kind";
import { useLanguage } from "../language/Language";

const TYPING_PAUSE = 300;

/** The list of one kind. Its search, filters and page are part of the address. */
export function ListPage<C extends Content>({ kind }: { kind: Kind<C> }) {
  const { texts } = useLanguage();
  const { fields, list } = texts.records;
  const own = texts.records[kind.path];
  const { params, withParam, change, clear } = useFilters();
  const { data: loaded, error, reload } = useLoaded<RecordList<C>>(`/api/${kind.path}?${params}`);
  // Deferred, so that another filter fades the rows instead of swapping them.
  const data = useDeferredValue(loaded);
  useEffect(() => {
    if (loaded) remember(kind.path, loaded.items);
  }, [loaded, kind.path]);

  // These are chosen in the table and not above it, so they need a way back.
  const chosen = ["page_name", "tag"].flatMap((name) => {
    const value = params.get(name);
    return value ? [{ name, value }] : [];
  });
  const isFiltered = [...params.keys()].some((name) => name !== "page" && name !== "site");

  return (
    <VStack gap={5}>
      <HStack hAlign="between" vAlign="end" gap={4} wrap="wrap">
        <VStack gap={1}>
          <Heading level={1}>{own.many}</Heading>
          <Text color="secondary">{own.intro}</Text>
        </VStack>
        <Button label={own.create} variant="primary" href={`/${kind.path}/new`} />
      </HStack>
      <VisitorNote onUndone={reload} />

      <HStack gap={3} wrap="wrap" vAlign="end">
        <SearchBox value={params.get("search") ?? ""} onChange={(text) => change("search", text)} />
        {kind.filters.map((filter) => (
          <Selector
            key={filter.name}
            label={fields[filter.name]}
            options={options(filter.options, texts)}
            placeholder={texts.common.all}
            hasClear
            width={160}
            value={params.get(filter.name)}
            onChange={(value) => change(filter.name, value)}
          />
        ))}
        <CheckboxInput
          label={list.archivedOnly}
          value={params.get("archived") === "true"}
          onChange={(isChecked) => change("archived", isChecked ? "true" : null)}
        />
        {chosen.map(({ name, value }) => (
          <Token
            key={name}
            label={name === "tag" ? list.tag(value) : list.page(value)}
            onRemove={() => change(name, null)}
          />
        ))}
      </HStack>

      {error && (
        <Problem
          title={list.notLoaded}
          error={error}
          action={{ label: texts.actions.tryAgain, onClick: reload }}
        />
      )}
      {!data && !error && <Loading />}
      {data && !error && (
        <VStack gap={3}>
          <div role="status">
            <Text color="secondary" hasTabularNumbers>
              {own.counted(data.total)}
            </Text>
          </div>
          <ViewTransition default="none" update="page-change">
          <div className="register">
            <Register kind={kind} data={data} withParam={withParam}>
              <EmptyState
                headingLevel={2}
                icon={<Icon icon={isFiltered ? SearchX : ClipboardList} size="lg" />}
                title={isFiltered ? list.nothingMatches : own.noneYet}
                description={isFiltered ? list.tryOther : list.addFirst}
                actions={isFiltered && <Button label={texts.actions.clearFilters} onClick={clear} />}
              />
            </Register>
          </div>
          </ViewTransition>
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

function Register<C extends Content>(props: {
  kind: Kind<C>;
  data: RecordList<C>;
  withParam: (name: string, value: string) => URLSearchParams;
  children: React.ReactNode;
}) {
  const { kind, data, withParam, children } = props;
  type Row = StoredRecord<C> & Record<string, unknown>;
  const { site } = useSite();
  const { fields } = useLanguage().texts.records;
  // With one site chosen, every row would say the same.
  const columns = kind.columns.filter((column) => !site || column.name !== "site");
  return (
    <Table<Row>
      data={data.items as Row[]}
      idKey="id"
      hasHover
      density="compact"
      emptyState={children}
      columns={[
        {
          key: "id",
          header: "ID",
          width: pixel(kind.idWidth),
          renderCell: (record) => (
            <Text type="code" textWrap="nowrap">
              {record.id}
            </Text>
          ),
        },
        {
          key: "title",
          header: fields.title,
          width: proportional(1, { minWidth: 260 }),
          renderCell: (record) => (
            <Link color="primary" weight="medium" href={`/${kind.path}/${record.id}`}>
              <GlidingTitle id={record.id}>
                <bdi>{record.content.title}</bdi>
              </GlidingTitle>
            </Link>
          ),
        },
        ...columns.map((column) => ({
          key: column.name,
          header: fields[column.name],
          width: pixel(column.width),
          renderCell: (record: Row) => (
            <Cell
              record={record}
              column={column}
              isFixed={
                column.name === "automation" ||
                kind.fields.some(({ name, options: own }) => name === column.name && own)
              }
              onFilter={(name, value) => `/${kind.path}?${withParam(name, value)}`}
            />
          ),
        })),
      ]}
    />
  );
}

/** Waits for a pause in the typing, so that not every letter is a request. */
function SearchBox({ value, onChange }: { value: string; onChange: (text: string) => void }) {
  const { list } = useLanguage().texts.records;
  const [text, setText] = useState(value);
  const [sent, setSent] = useState(value);
  const [known, setKnown] = useState(value);
  // The address follows what was typed a moment later, and must not undo newer letters. Only a
  // change by something else, such as Clear filters or the Back button, replaces the text.
  if (value !== known) {
    setKnown(value);
    if (value !== sent) {
      setSent(value);
      setText(value);
    }
  }
  useEffect(() => {
    if (text === sent) return;
    const timer = setTimeout(() => {
      setSent(text);
      onChange(text);
    }, TYPING_PAUSE);
    return () => clearTimeout(timer);
  });
  return (
    <div className="search">
      <TextInput
        type="search"
        label={list.search}
        startIcon="search"
        width="100%"
        value={text}
        onChange={setText}
      />
    </div>
  );
}

function Loading() {
  return (
    <VStack gap={2}>
      {Array.from({ length: 8 }, (_, index) => (
        <Skeleton key={index} height={36} index={index} />
      ))}
    </VStack>
  );
}
