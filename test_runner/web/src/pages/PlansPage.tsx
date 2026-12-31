import { AlertDialog } from "@astryxdesign/core/AlertDialog";
import { Button } from "@astryxdesign/core/Button";
import { Collapsible } from "@astryxdesign/core/Collapsible";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { IconButton } from "@astryxdesign/core/IconButton";
import { Link } from "@astryxdesign/core/Link";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { Switch } from "@astryxdesign/core/Switch";
import { pixel, proportional, Table } from "@astryxdesign/core/Table";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import {
  Accessibility,
  ClipboardList,
  Flame,
  MonitorCheck,
  Pencil,
  Plus,
  Search,
  Settings,
  ShieldCheck,
  ShoppingCart,
  Trash2,
  UserRound,
  type LucideIcon,
} from "lucide-react";
import { useState } from "react";

import type { CaseContent, StoredRecord } from "../api/client";
import { useSession } from "../api/session";
import { useSite } from "../api/site";
import { useAll } from "../api/useAll";
import { useChanges } from "../api/useChanges";
import { Bar } from "../components/Bar";
import { AddCases, PlanForm } from "../components/PlanDialogs";
import { Problem } from "../components/Problem";
import { VisitorNote } from "../components/VisitorNote";
import { nameOf, words } from "../kinds/kind";
import { plansWith, withoutCase, type Plan } from "../kinds/plans";
import { useLanguage } from "../language/Language";
import { Sections } from "../sections/Sections";

type Case = StoredRecord<CaseContent>;
type Row = Case & Record<string, unknown>;

/** By the ID of a plan. One that a visitor added has none. */
const ICONS: Record<string, LucideIcon> = {
  smoke: Flame,
  browse: Search,
  buy: ShoppingCart,
  accounts: UserRound,
  security: ShieldCheck,
  accessibility: Accessibility,
  admin: Settings,
  "test-runner": MonitorCheck,
};

const sectionOf = (plan: Plan) => `section-${plan.id}`;

/** Every plan with its test cases. What visitors change stays in their browser. */
export function PlansPage() {
  const { site, onSite } = useSite();
  const { items, error, reload } = useAll<Case>(onSite("/api/cases"));
  const [isOnlyManual, setIsOnlyManual] = useState(false);
  const [isCreating, setIsCreating] = useState(false);
  const { texts } = useLanguage();
  const { plans: names } = texts;
  const { plans: changes } = useChanges();
  const plans = plansWith(changes)
    .map((plan) => ({ plan, cases: items?.filter(plan.includes) ?? [] }))
    // Another site has its own plans. A plan that the visitor made or changed never hides.
    .filter(({ plan, cases }) => plan.isChanged || cases.length > 0);
  const sections = plans.map(({ plan }) => ({
    id: sectionOf(plan),
    label: plan.name,
    icon: ICONS[plan.id] ?? ClipboardList,
  }));
  return (
    <Sections label={names.menu} items={items ? sections : []} compact>
      <VStack gap={6}>
      <HStack hAlign="between" vAlign="end" gap={4} wrap="wrap">
        <VStack gap={1}>
          <Heading level={1}>{names.title}</Heading>
          <Text color="secondary">{names.intro}</Text>
        </VStack>
        <Button
          label={names.create}
          variant="primary"
          isDisabled={!items}
          onClick={() => setIsCreating(true)}
        />
      </HStack>
      <VisitorNote onUndone={reload} />
      {error && (
        <Problem
          title={names.notLoaded}
          error={error}
          action={{ label: texts.actions.tryAgain, onClick: reload }}
        />
      )}
      {!items && !error && <Skeleton height={480} />}
      {items && plans.length > 0 && (
        <Switch
          label={names.onlyManual}
          value={isOnlyManual}
          onChange={setIsOnlyManual}
        />
      )}
      {items && plans.length === 0 && (
        <Text color="secondary">{names.noneOnSite}</Text>
      )}
      {items &&
        plans.map(({ plan, cases }, index) => (
          <PlanBox
            key={`${plan.id} ${site}`}
            plan={plan}
            cases={cases}
            others={items.filter((record) => !cases.includes(record))}
            isFirst={index === 0}
            isOnlyManual={isOnlyManual}
          />
        ))}
      {isCreating && items && <PlanForm cases={items} onClose={() => setIsCreating(false)} />}
      </VStack>
    </Sections>
  );
}

interface PlanBoxProps {
  plan: Plan;
  cases: Case[];
  /** The cases that are not in this plan. */
  others: Case[];
  isFirst: boolean;
  /** Leaves out the cases that a test already covers. */
  isOnlyManual: boolean;
}

function PlanBox({ plan, cases, others, isFirst, isOnlyManual }: PlanBoxProps) {
  const { api } = useSession();
  const { plans: names, actions, counts, records } = useLanguage().texts;
  const [open, setOpen] = useState<"add" | "edit" | "remove" | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const close = () => setOpen(null);
  const attempt = (change: () => void) => {
    close();
    try {
      change();
      setError(null);
    } catch (problem) {
      setError(problem as Error);
    }
  };
  const automated = cases.filter((record) => record.linked_test).length;
  const shown = isOnlyManual ? cases.filter((record) => !record.linked_test) : cases;
  return (
    <section
      id={sectionOf(plan)}
      className="plan story-section"
      tabIndex={-1}
      aria-labelledby={`plan-${plan.id}`}
    >
      <div className="plan-head">
        <VStack gap={0}>
          <Heading level={2} id={`plan-${plan.id}`}>
            <bdi>{plan.name}</bdi>
          </Heading>
          <Text color="secondary"><bdi>{plan.goal}</bdi></Text>
        </VStack>
        <VStack gap={2}>
          <Text hasTabularNumbers>
            {names.automatedOf(automated, cases.length)}
          </Text>
          <Bar>
            <span data-status="automated" style={{ flexGrow: automated }} />
            <span style={{ flexGrow: cases.length - automated }} />
          </Bar>
        </VStack>
        <HStack gap={1} vAlign="center" wrap="wrap">
          <Button
            label={names.addTo(plan.name)}
            icon={<Icon icon={Plus} size="sm" color="inherit" />}
            onClick={() => setOpen("add")}
          >
            {names.add}
          </Button>
          <IconButton
            variant="ghost"
            label={names.edit(plan.name)}
            icon={<Icon icon={Pencil} size="sm" color="inherit" />}
            onClick={() => setOpen("edit")}
          />
          <IconButton
            variant="ghost"
            label={names.remove(plan.name)}
            icon={<Icon icon={Trash2} size="sm" color="inherit" />}
            onClick={() => setOpen("remove")}
          />
        </HStack>
      </div>
      {error && <Problem title={records.one.nothingChanged} error={error} />}
      <Collapsible
        defaultIsOpen={isFirst}
        chevronPosition="start"
        trigger={<Text>
            {cases.length === 0
              ? names.noCases
              : shown.length === 0
                ? names.allAutomated
                : counts.testCases(shown.length)}
          </Text>}
      >
        {shown.length > 0 ? (
          <Cases
            cases={shown}
            onRemove={({ id }) =>
              attempt(() => api.changes.changePlan(plan.id, (old) => withoutCase(old, id)))
            }
          />
        ) : (
          <Text color="secondary">
            {cases.length === 0
              ? names.empty
              : names.nothingManual}
          </Text>
        )}
      </Collapsible>
      {open === "add" && <AddCases plan={plan} others={others} onClose={close} />}
      {open === "edit" && <PlanForm plan={plan} cases={[]} onClose={close} />}
      <AlertDialog
        isOpen={open === "remove"}
        onOpenChange={close}
        title={names.removeTitle(plan.name)}
        description={names.removal}
        actionLabel={actions.remove}
        onAction={() => attempt(() => api.changes.removePlan(plan.id))}
      />
    </section>
  );
}

function Cases({ cases, onRemove }: { cases: Case[]; onRemove: (record: Case) => void }) {
  const { texts } = useLanguage();
  const { plans: names } = texts;
  return (
    <div className="register">
      <Table<Row>
        data={cases as Row[]}
        idKey="id"
        hasHover
        density="compact"
        columns={[
          {
            key: "id",
            header: "ID",
            width: pixel(96),
            renderCell: ({ id }) => (
              <Link type="code" href={`/cases/${id}`}>
                {id}
              </Link>
            ),
          },
          {
            key: "title",
            header: names.testCase,
            width: proportional(1, { minWidth: 240 }),
            renderCell: ({ content }) => <bdi>{content.title}</bdi>,
          },
          {
            key: "site",
            header: names.siteAndPage,
            width: pixel(208),
            renderCell: ({ content }) => `${nameOf(content.site)}, ${words(content.page).toLowerCase()}`,
          },
          {
            key: "automation",
            header: texts.records.fields.status,
            width: pixel(144),
            renderCell: (record) => (
              <Token
                size="sm"
                color={record.linked_test ? "green" : "default"}
                label={record.linked_test ? texts.values.automated : texts.values.not_automated}
              />
            ),
          },
          {
            key: "remove",
            header: texts.actions.remove,
            width: pixel(88),
            renderCell: (record) => (
              <IconButton
                size="sm"
                variant="ghost"
                label={names.remove(record.id)}
                icon={<Icon icon={Trash2} size="sm" color="inherit" />}
                onClick={() => onRemove(record)}
              />
            ),
          },
        ]}
      />
    </div>
  );
}
