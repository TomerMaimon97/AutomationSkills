import { AlertDialog } from "@astryxdesign/core/AlertDialog";
import { Button } from "@astryxdesign/core/Button";
import { Grid } from "@astryxdesign/core/Grid";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Link } from "@astryxdesign/core/Link";
import { MetadataList, MetadataListItem } from "@astryxdesign/core/MetadataList";
import { Selector } from "@astryxdesign/core/Selector";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { pixel, proportional, Table } from "@astryxdesign/core/Table";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { useRef, useState } from "react";
import { useNavigate, useParams } from "react-router";

import type {
  BugContent,
  CaseResult,
  CaseStep,
  Content,
  RecordList,
  Revision,
  StoredRecord,
} from "../api/client";
import { useSession } from "../api/session";
import { useSite } from "../api/site";
import { useLoaded } from "../api/useLoaded";
import { Problem } from "../components/Problem";
import { Result } from "../components/Result";
import { automation, FieldValue, label, read } from "../components/Value";
import { VisitorNote } from "../components/VisitorNote";
import { words, type Field, type Kind } from "../kinds/kind";
import { moment, target } from "../kinds/runs";

/** Everything about one record. */
export function RecordPage<C extends Content>({ kind }: { kind: Kind<C> }) {
  const { id = "" } = useParams();
  const { api } = useSession();
  const { onSite } = useSite();
  const address = `/api/${kind.path}/${encodeURIComponent(id)}`;
  const { data: record, error, reload } = useLoaded<StoredRecord<C>>(address);
  const history = useLoaded<Revision<C>[]>(`${address}/history`);
  const [refusal, setRefusal] = useState<Error | null>(null);
  const [isRemoving, setIsRemoving] = useState(false);
  const navigate = useNavigate();

  const status = useRef<HTMLDivElement>(null);

  const refresh = () => {
    setRefusal(null);
    reload();
    history.reload();
  };
  const save = async (content: C) => {
    try {
      await api.save(address, { version: record?.version, content });
      refresh();
      // Lights up what was saved, without drawing it anew, which would lose the focus.
      if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches)
        status.current?.animate(
          [{ boxShadow: "0 0 0 3px var(--color-accent)" }, { boxShadow: "0 0 0 3px transparent" }],
          { duration: 900, easing: "ease-out" },
        );
    } catch (problem) {
      setRefusal(problem as Error);
    }
  };

  const remove = () => {
    setIsRemoving(false);
    try {
      api.remove(address);
      void navigate(onSite(`/${kind.path}`));
    } catch (problem) {
      setRefusal(problem as Error);
    }
  };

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
    (field) => !["text", "steps"].includes(field.type) && !["title", "status"].includes(field.name),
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
        <HStack gap={2} wrap="wrap" vAlign="end">
          <div ref={status} className="saved">
            <Selector
              label="Status"
              width={144}
              options={kind.fields.find((field) => field.name === "status")?.options ?? []}
              value={String(read(content, "status"))}
              onChange={(value) => void save({ ...content, status: value })}
            />
          </div>
          <Button label="Edit" variant="primary" href={`/${kind.path}/${record.id}/edit`} />
          <Button
            label={content.archived ? "Bring back" : "Archive"}
            clickAction={() => save({ ...content, archived: !content.archived })}
          />
          <Button label="Remove" variant="ghost" onClick={() => setIsRemoving(true)} />
        </HStack>
        <VisitorNote />
      </VStack>
      {refusal && (
        <Problem
          title="Nothing was changed"
          error={refusal}
          action={{ label: "Reload", onClick: refresh }}
        />
      )}

      <AlertDialog
        isOpen={isRemoving}
        onOpenChange={setIsRemoving}
        title={`Remove ${record.id}?`}
        description={`It disappears only in this browser. To bring it back, choose Undo all my changes in the list of ${kind.many.toLowerCase()}, which undoes your other changes too. A ${kind.one} that you added yourself is gone for good.`}
        actionLabel="Remove"
        onAction={remove}
      />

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
      <History
        revisions={history.data ?? []}
        current={record.version}
        onRestore={save}
      />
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

function History<C extends Content>(props: {
  revisions: Revision<C>[];
  current: number;
  onRestore: (content: C) => Promise<void>;
}) {
  const { revisions, current, onRestore } = props;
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
              {revision.version !== current ? (
                <Button
                  size="sm"
                  label={`Restore version ${revision.version}`}
                  clickAction={() => onRestore(revision.content)}
                />
              ) : (
                <Text color="secondary">Current</Text>
              )}
            </Grid>
          </li>
        ))}
      </VStack>
    </VStack>
  );
}
