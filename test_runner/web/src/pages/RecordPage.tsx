import { Grid } from "@astryxdesign/core/Grid";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Link } from "@astryxdesign/core/Link";
import { MetadataList, MetadataListItem } from "@astryxdesign/core/MetadataList";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { pixel, proportional, Table } from "@astryxdesign/core/Table";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { useParams } from "react-router";

import type {
  BugContent,
  CaseResult,
  CaseStep,
  Content,
  RecordList,
  Revision,
  StoredRecord,
} from "../api/client";
import { useSite } from "../api/site";
import { useLoaded } from "../api/useLoaded";
import { Problem } from "../components/Problem";
import { Result } from "../components/Result";
import { automation, FieldValue, label, read } from "../components/Value";
import { words, type Field, type Kind } from "../kinds/kind";
import { moment, target } from "../kinds/runs";

/** Everything about one record. */
export function RecordPage({ kind }: { kind: Kind }) {
  const { id = "" } = useParams();
  const { onSite } = useSite();
  const address = `/api/${kind.path}/${encodeURIComponent(id)}`;
  const { data: record, error, reload } = useLoaded<StoredRecord<Content>>(address);
  const history = useLoaded<Revision<Content>[]>(`${address}/history`);

  const back = <Link href={onSite(`/${kind.path}`)}>{`All ${kind.many.toLowerCase()}`}</Link>;
  if (error) {
    return (
      <VStack gap={4} hAlign="start">
        {back}
        <Problem
          title={`This ${kind.one} could not be loaded`}
          error={error}
          action={{ label: "Try again", onClick: reload }}
        />
      </VStack>
    );
  }
  if (!record) return <Skeleton height={320} />;

  const { content } = record;
  const texts = kind.fields.filter((field) => field.type === "text" && read(content, field.name));
  const facts = kind.fields.filter(
    (field) => !["text", "steps"].includes(field.type) && field.name !== "title",
  );
  return (
    <VStack gap={6}>
      <VStack gap={2} hAlign="start">
        {back}
        <Text type="code" color="secondary">
          {record.id}
          {content.archived ? ", archived" : ""}
        </Text>
        <Heading level={1} wordBreak="break-word">
          {content.title}
        </Heading>
      </VStack>
      <Facts fields={facts} record={record} />
      {texts.map((field) => (
        <VStack key={field.name} gap={1}>
          <Heading level={2}>{field.label}</Heading>
          <p className="written">{String(read(content, field.name))}</p>
        </VStack>
      ))}
      <Steps steps={(read(content, "steps") as CaseStep[] | undefined) ?? []} />
      {kind.path === "cases" && <RelatedBugs id={record.id} />}
      {kind.path === "cases" && <LatestResults id={record.id} />}
      <History revisions={history.data ?? []} current={record.version} />
    </VStack>
  );
}

function Facts({ fields, record }: { fields: Field[]; record: StoredRecord<Content> }) {
  return (
    <MetadataList columns="multi">
      {fields.map((field) => (
        <MetadataListItem key={field.name} label={field.label}>
          <FieldValue field={field} value={read(record.content, field.name)} />
        </MetadataListItem>
      ))}
      {"level" in record.content && (
        <MetadataListItem label="Automation">
          <Text type={record.linked_test ? "code" : "body"} wordBreak="break-all">
            {record.linked_test ?? label(automation(record))}
          </Text>
        </MetadataListItem>
      )}
    </MetadataList>
  );
}

function Steps({ steps }: { steps: CaseStep[] }) {
  if (steps.length === 0) return null;
  const rows = steps.map((step, index) => ({ number: String(index + 1), ...step }));
  return (
    <VStack gap={2}>
      <Heading level={2}>Steps</Heading>
      <div className="register">
        <Table
          data={rows}
          idKey="number"
          density="compact"
          verticalAlign="top"
          columns={[
            { key: "number", header: "Step", width: pixel(64) },
            {
              key: "action",
              header: "Action",
              width: proportional(1, { minWidth: 200 }),
              renderCell: (step) => <p className="written">{step.action}</p>,
            },
            {
              key: "expected",
              header: "Expected result",
              width: proportional(1, { minWidth: 200 }),
              renderCell: (step) => <p className="written">{step.expected}</p>,
            },
          ]}
        />
      </div>
    </VStack>
  );
}

function RelatedBugs({ id }: { id: string }) {
  const { data } = useLoaded<RecordList<BugContent>>(
    `/api/bugs?test_case=${encodeURIComponent(id)}`,
  );
  if (!data || data.total === 0) return null;
  return (
    <VStack gap={2}>
      <Heading level={2}>Bugs</Heading>
      {data.items.map((bug) => (
        <HStack key={bug.id} gap={3} wrap="wrap">
          <Text type="code">{bug.id}</Text>
          <Link href={`/bugs/${bug.id}`}>{bug.content.title}</Link>
          <Text color="secondary">{words(bug.content.status ?? "open")}</Text>
        </HStack>
      ))}
    </VStack>
  );
}

function LatestResults({ id }: { id: string }) {
  const { data } = useLoaded<CaseResult[]>(`/api/cases/${encodeURIComponent(id)}/results`);
  if (!data || data.length === 0) return null;
  return (
    <VStack gap={2}>
      <Heading level={2}>Latest results</Heading>
      <VStack as="ul" gap={2}>
        {data.map(({ run, status }, index) => (
          <li key={index}>
            <HStack gap={3} wrap="wrap">
              <Result status={status} />
              <Link href={`/runs/${run.id}`}>{moment(run.started_at)}</Link>
              <Text color="secondary">{target(run)}</Text>
            </HStack>
          </li>
        ))}
      </VStack>
    </VStack>
  );
}

function History(props: { revisions: Revision<Content>[]; current: number }) {
  const { revisions, current } = props;
  return (
    <VStack gap={2}>
      <Heading level={2}>History</Heading>
      <VStack as="ol" gap={2}>
        {revisions.map((revision) => (
          <li key={revision.version}>
            <Grid columns={{ minWidth: 180, repeat: "fit" }} gap={3} align="center">
              <Text hasTabularNumbers>Version {revision.version}</Text>
              <Text color="secondary">
                {words(revision.author)}, {moment(revision.saved_at)}
              </Text>
              <Text>{revision.content.title}</Text>
              <Text color="secondary">{revision.version === current ? "Current" : ""}</Text>
            </Grid>
          </li>
        ))}
      </VStack>
    </VStack>
  );
}
