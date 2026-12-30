import { Banner } from "@astryxdesign/core/Banner";
import { Button } from "@astryxdesign/core/Button";
import { Collapsible } from "@astryxdesign/core/Collapsible";
import { Dialog, DialogHeader } from "@astryxdesign/core/Dialog";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { IconButton } from "@astryxdesign/core/IconButton";
import { Link } from "@astryxdesign/core/Link";
import { MultiSelector } from "@astryxdesign/core/MultiSelector";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { Switch } from "@astryxdesign/core/Switch";
import { pixel, proportional, Table } from "@astryxdesign/core/Table";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import { Lock, Plus, Trash2 } from "lucide-react";
import { useState } from "react";

import type { CaseContent, StoredRecord } from "../api/client";
import { useSite } from "../api/site";
import { useAll } from "../api/useAll";
import { Bar } from "../components/Bar";
import { Problem } from "../components/Problem";
import { label } from "../components/Value";
import { SITES, words } from "../kinds/kind";
import { PLANS, type Plan } from "../kinds/plans";

type Case = StoredRecord<CaseContent>;
type Row = Case & Record<string, unknown>;

/** Every plan with its test cases. Visitors can try to change one, which is refused. */
export function PlansPage() {
  const { site, onSite } = useSite();
  const { items, error, reload } = useAll<Case>(onSite("/api/cases"));
  const [isOnlyManual, setIsOnlyManual] = useState(false);
  const plans = PLANS.map((plan) => ({
    plan,
    cases: items?.filter(({ content }) => plan.includes(content)) ?? [],
  })).filter(({ cases }) => cases.length > 0);
  return (
    <VStack gap={6}>
      <VStack gap={1}>
        <Heading level={1}>Test plans</Heading>
        <Text color="secondary">
          The test cases that belong together, and how many of them are automated.
        </Text>
      </VStack>
      {error && (
        <Problem
          title="The test plans could not be loaded"
          error={error}
          action={{ label: "Try again", onClick: reload }}
        />
      )}
      {!items && !error && <Skeleton height={480} />}
      {items && plans.length > 0 && (
        <Switch
          label="Not automated only"
          value={isOnlyManual}
          onChange={setIsOnlyManual}
        />
      )}
      {items && plans.length === 0 && (
        <Text color="secondary">This site has no test plans yet.</Text>
      )}
      {items &&
        plans.map(({ plan, cases }, index) => (
          <PlanBox
            // Another site shows other cases, so an earlier refusal goes.
            key={`${plan.id} ${site}`}
            plan={plan}
            cases={cases}
            others={items.filter((record) => !cases.includes(record))}
            isFirst={index === 0}
            isOnlyManual={isOnlyManual}
          />
        ))}
    </VStack>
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
  const [isAdding, setIsAdding] = useState(false);
  const [refused, setRefused] = useState("");
  const automated = cases.filter((record) => record.linked_test).length;
  const shown = isOnlyManual ? cases.filter((record) => !record.linked_test) : cases;
  return (
    <section className="plan" aria-labelledby={`plan-${plan.id}`}>
      <div className="plan-head">
        <VStack gap={0}>
          <Heading level={2} id={`plan-${plan.id}`}>
            {plan.name}
          </Heading>
          <Text color="secondary">{plan.goal}</Text>
        </VStack>
        <VStack gap={2}>
          <Text hasTabularNumbers>
            {automated} of {cases.length} automated
          </Text>
          <Bar>
            <span data-status="automated" style={{ flexGrow: automated }} />
            <span style={{ flexGrow: cases.length - automated }} />
          </Bar>
        </VStack>
        <Button
          label={`Add test cases to ${plan.name}`}
          icon={<Icon icon={Plus} size="sm" color="inherit" />}
          onClick={() => setIsAdding(true)}
        >
          Add test cases
        </Button>
      </div>
      {refused && <Refusal what={refused} onDismiss={() => setRefused("")} />}
      <Collapsible
        defaultIsOpen={isFirst}
        chevronPosition="start"
        trigger={<Text>
            {shown.length === 0
              ? "All automated"
              : shown.length === 1
                ? "1 test case"
                : `${shown.length} test cases`}
          </Text>}
      >
        {shown.length > 0 ? (
          <Cases
            cases={shown}
            onRemove={({ id }) => setRefused(`${id} is still in ${plan.name}.`)}
          />
        ) : (
          <Text color="secondary">Every case in this plan is automated.</Text>
        )}
      </Collapsible>
      {isAdding && <AddCases plan={plan} others={others} onClose={() => setIsAdding(false)} />}
    </section>
  );
}

function Refusal({ what, onDismiss }: { what: string; onDismiss?: () => void }) {
  return (
    <div role="alert">
      <Banner
        status="warning"
        icon={<Icon icon={Lock} size="sm" color="inherit" />}
        title="You do not have permission to change test plans"
        description={`Only the owner of this site can. ${what}`}
        {...(onDismiss && { isDismissable: true, onDismiss })}
      />
    </div>
  );
}

function Cases({ cases, onRemove }: { cases: Case[]; onRemove: (record: Case) => void }) {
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
            header: "Test case",
            width: proportional(1, { minWidth: 240 }),
            renderCell: ({ content }) => content.title,
          },
          {
            key: "site",
            header: "Site and page",
            width: pixel(208),
            renderCell: ({ content }) => `${label(content.site, SITES)}, ${words(content.page).toLowerCase()}`,
          },
          {
            key: "automation",
            header: "Status",
            width: pixel(144),
            renderCell: (record) => (
              <Token
                size="sm"
                color={record.linked_test ? "green" : "default"}
                label={record.linked_test ? "Automated" : "Not automated"}
              />
            ),
          },
          {
            key: "remove",
            header: "Remove",
            width: pixel(88),
            renderCell: (record) => (
              <IconButton
                size="sm"
                variant="ghost"
                label={`Remove ${record.id}`}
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

function AddCases(props: { plan: Plan; others: Case[]; onClose: () => void }) {
  const { plan, others, onClose } = props;
  const [chosen, setChosen] = useState<string[]>([]);
  const [isRefused, setIsRefused] = useState(false);
  const add = chosen.length === 1 ? "Add 1 test case" : `Add ${chosen.length} test cases`;
  return (
    <Dialog isOpen onOpenChange={onClose} purpose="form" width={560}>
      <VStack gap={4}>
        <DialogHeader title={`Add test cases to ${plan.name}`} onOpenChange={onClose} />
        <MultiSelector
          label="Test cases"
          placeholder="Choose test cases"
          hasSearch
          hasClear
          options={others.map((record) => ({
            value: record.id,
            label: `${record.id} ${record.content.title}`,
          }))}
          value={chosen}
          onChange={(value) => {
            setChosen(value);
            setIsRefused(false);
          }}
        />
        {isRefused && <Refusal what="Nothing was added." />}
        <HStack gap={2} hAlign="end">
          <Button label="Cancel" variant="ghost" onClick={onClose} />
          <Button
            label={chosen.length === 0 ? "Add test cases" : add}
            variant="primary"
            isDisabled={chosen.length === 0}
            onClick={() => setIsRefused(true)}
          />
        </HStack>
      </VStack>
    </Dialog>
  );
}
