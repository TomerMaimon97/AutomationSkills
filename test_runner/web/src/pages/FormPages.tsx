import { Heading } from "@astryxdesign/core/Heading";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { VStack } from "@astryxdesign/core/VStack";
import { useNavigate, useParams } from "react-router";

import type { Content, StoredRecord } from "../api/client";
import { useSession } from "../api/session";
import { useSite } from "../api/site";
import { useLoaded } from "../api/useLoaded";
import { Problem } from "../components/Problem";
import { RecordForm } from "../components/RecordForm";
import { VisitorNote } from "../components/VisitorNote";
import type { Kind } from "../kinds/kind";
import { useLanguage } from "../language/Language";

export function NewPage<C extends Content>({ kind }: { kind: Kind<C> }) {
  const { api } = useSession();
  const { site, onSite } = useSite();
  const navigate = useNavigate();
  const { texts } = useLanguage();
  return (
    <VStack gap={5}>
      <Heading level={1}>{texts.records[kind.path].create}</Heading>
      <VisitorNote />
      <RecordForm
        kind={kind}
        initial={site ? { ...kind.empty, site } : kind.empty}
        cancelHref={onSite(`/${kind.path}`)}
        onSave={async (content) => {
          const record = await api.save<StoredRecord<C>>(`/api/${kind.path}`, content);
          await navigate(`/${kind.path}/${record.id}`);
        }}
      />
    </VStack>
  );
}

export function EditPage<C extends Content>({ kind }: { kind: Kind<C> }) {
  const { id = "" } = useParams();
  const { api } = useSession();
  const navigate = useNavigate();
  const { texts } = useLanguage();
  const address = `/api/${kind.path}/${encodeURIComponent(id)}`;
  const { data: record, error, reload } = useLoaded<StoredRecord<C>>(address);

  if (error) {
    return (
      <Problem
        title={texts.records[kind.path].notLoaded}
        error={error}
        action={{ label: texts.actions.tryAgain, onClick: reload }}
      />
    );
  }
  if (!record) return <Skeleton height={320} />;
  return (
    <VStack gap={5}>
      <Heading level={1}>{texts.records.one.editOne(record.id)}</Heading>
      <VisitorNote />
      <RecordForm
        // Reloading after a conflict starts again from the newer version.
        key={record.version}
        kind={kind}
        initial={record.content}
        cancelHref={`/${kind.path}/${record.id}`}
        onReload={reload}
        onSave={async (content) => {
          await api.save(address, { version: record.version, content });
          await navigate(`/${kind.path}/${record.id}`);
        }}
      />
    </VStack>
  );
}
