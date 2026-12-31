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
import { knownTitle } from "../api/knownTitles";
import { useSite } from "../api/site";
import { useLoaded } from "../api/useLoaded";
import { GlidingTitle } from "../components/GlidingTitle";
import { Problem } from "../components/Problem";
import { Result } from "../components/Result";
import { automation, FieldValue, read } from "../components/Value";
import { VisitorNote } from "../components/VisitorNote";
import { options, valueText, type Field, type Kind } from "../kinds/kind";
import { target } from "../kinds/runs";
import { useLanguage } from "../language/Language";

/** Everything about one record. */
export function RecordPage<C extends Content>({ kind }: { kind: Kind<C> }) {
  const { id = "" } = useParams();
  const { api } = useSession();
  const { onSite } = useSite();
  const { texts } = useLanguage();
  const own = texts.records[kind.path];
  const { one, fields } = texts.records;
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

  const back = <Link href={onSite(`/${kind.path}`)}>{own.all}</Link>;
  if (error) {
    return (
      <VStack gap={4} hAlign="start">
        {back}
        <Problem
          title={own.notLoaded}
          error={error}
          action={{ label: texts.actions.tryAgain, onClick: reload }}
        />
      </VStack>
    );
  }
  const title = record?.content.title ?? knownTitle(kind.path, id);
  const heading = title && (
    <Heading level={1} wordBreak="break-word">
      <GlidingTitle id={id}>
        <bdi>{title}</bdi>
      </GlidingTitle>
    </Heading>
  );
  if (!record)
    return (
      <VStack gap={6}>
        <VStack gap={2} hAlign="start">
          {back}
          <Text type="code" color="secondary">
            {id}
          </Text>
          {heading}
        </VStack>
        <Skeleton height={320} />
      </VStack>
    );

  const { content } = record;
  const written = kind.fields.filter((field) => field.type === "text" && read(content, field.name));
  const facts = kind.fields.filter(
    (field) => !["text", "steps"].includes(field.type) && !["title", "status"].includes(field.name),
  );
  return (
    <VStack gap={6}>
      <VStack gap={2} hAlign="start">
        {back}
        <Text type="code" color="secondary">
          {record.id}
          {content.archived ? `, ${one.archived}` : ""}
        </Text>
        {heading}
        <HStack gap={2} wrap="wrap" vAlign="end">
          <div ref={status} className="saved">
            <Selector
              label={fields.status}
              width={144}
              options={options(
                kind.fields.find((field) => field.name === "status")?.options ?? [],
                texts,
              )}
              value={String(read(content, "status"))}
              onChange={(value) => void save({ ...content, status: value })}
            />
          </div>
          <Button label={one.edit} variant="primary" href={`/${kind.path}/${record.id}/edit`} />
          <Button
            label={content.archived ? one.bringBack : one.archive}
            clickAction={() => save({ ...content, archived: !content.archived })}
          />
          <Button label={texts.actions.remove} variant="ghost" onClick={() => setIsRemoving(true)} />
        </HStack>
        <VisitorNote />
      </VStack>
      {refusal && (
        <Problem
          title={one.nothingChanged}
          error={refusal}
          action={{ label: one.reload, onClick: refresh }}
        />
      )}

      <AlertDialog
        isOpen={isRemoving}
        onOpenChange={setIsRemoving}
        title={one.removeOne(record.id)}
        description={own.removal}
        actionLabel={texts.actions.remove}
        onAction={remove}
      />

      <Facts fields={facts} record={record} />
      {written.map((field) => (
        <VStack key={field.name} gap={1}>
          <Heading level={2}>{fields[field.name]}</Heading>
          <p className="written" dir="auto">{String(read(content, field.name))}</p>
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
  const { texts } = useLanguage();
  return (
    <MetadataList columns="multi">
      {fields.map((field) => (
        <MetadataListItem key={field.name} label={texts.records.fields[field.name]}>
          <FieldValue field={field} value={read(record.content, field.name)} />
        </MetadataListItem>
      ))}
      {"level" in record.content && (
        <MetadataListItem label={texts.records.fields.automation}>
          <Text type={record.linked_test ? "code" : "body"} wordBreak="break-all">
            {record.linked_test ?? valueText(automation(record), texts)}
          </Text>
        </MetadataListItem>
      )}
    </MetadataList>
  );
}

function Steps({ steps }: { steps: CaseStep[] }) {
  const { fields, one } = useLanguage().texts.records;
  if (steps.length === 0) return null;
  const rows = steps.map((step, index) => ({ number: String(index + 1), ...step }));
  return (
    <VStack gap={2}>
      <Heading level={2}>{fields.steps}</Heading>
      <div className="register">
        <Table
          data={rows}
          idKey="number"
          density="compact"
          verticalAlign="top"
          columns={[
            { key: "number", header: one.step, width: pixel(64) },
            {
              key: "action",
              header: one.action,
              width: proportional(1, { minWidth: 200 }),
              renderCell: (step) => <p className="written" dir="auto">{step.action}</p>,
            },
            {
              key: "expected",
              header: fields.expected,
              width: proportional(1, { minWidth: 200 }),
              renderCell: (step) => <p className="written" dir="auto">{step.expected}</p>,
            },
          ]}
        />
      </div>
    </VStack>
  );
}

function RelatedBugs({ id }: { id: string }) {
  const { texts } = useLanguage();
  const { data } = useLoaded<RecordList<BugContent>>(
    `/api/bugs?test_case=${encodeURIComponent(id)}`,
  );
  if (!data || data.total === 0) return null;
  return (
    <VStack gap={2}>
      <Heading level={2}>{texts.records.bugs.many}</Heading>
      {data.items.map((bug) => (
        <HStack key={bug.id} gap={3} wrap="wrap">
          <Text type="code">{bug.id}</Text>
          <Link href={`/bugs/${bug.id}`}><bdi>{bug.content.title}</bdi></Link>
          <Text color="secondary">{valueText(bug.content.status ?? "open", texts)}</Text>
        </HStack>
      ))}
    </VStack>
  );
}

function LatestResults({ id }: { id: string }) {
  const language = useLanguage();
  const { data } = useLoaded<CaseResult[]>(`/api/cases/${encodeURIComponent(id)}/results`);
  if (!data || data.length === 0) return null;
  return (
    <VStack gap={2}>
      <Heading level={2}>{language.texts.records.one.latestResults}</Heading>
      <VStack as="ul" gap={2}>
        {data.map(({ run, status }, index) => (
          <li key={index}>
            <HStack gap={3} wrap="wrap">
              <Result status={status} />
              <Link href={`/runs/${run.id}`}>{language.format.moment(run.started_at)}</Link>
              <Text color="secondary">{target(run, language)}</Text>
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
  const { texts, format } = useLanguage();
  const { one } = texts.records;
  return (
    <VStack gap={2}>
      <Heading level={2}>{one.history}</Heading>
      <VStack as="ol" gap={2}>
        {revisions.map((revision) => (
          <li key={revision.version}>
            <Grid columns={{ minWidth: 180, repeat: "fit" }} gap={3} align="center">
              <Text hasTabularNumbers>{one.version(revision.version)}</Text>
              <Text color="secondary">
                <bdi>{valueText(revision.author, texts)}</bdi>, {format.moment(revision.saved_at)}
              </Text>
              <Text>
                <bdi>{revision.content.title}</bdi>
              </Text>
              {revision.version !== current ? (
                <Button
                  size="sm"
                  label={one.restore(revision.version)}
                  clickAction={() => onRestore(revision.content)}
                />
              ) : (
                <Text color="secondary">{one.current}</Text>
              )}
            </Grid>
          </li>
        ))}
      </VStack>
    </VStack>
  );
}
