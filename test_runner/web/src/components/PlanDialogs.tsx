import { Button } from "@astryxdesign/core/Button";
import { Dialog, DialogHeader } from "@astryxdesign/core/Dialog";
import { HStack } from "@astryxdesign/core/HStack";
import { MultiSelector } from "@astryxdesign/core/MultiSelector";
import { TextArea } from "@astryxdesign/core/TextArea";
import { TextInput } from "@astryxdesign/core/TextInput";
import { VStack } from "@astryxdesign/core/VStack";
import { useState, type FormEvent, type ReactNode } from "react";

import { checkedPlan } from "../api/checks";
import type { CaseContent, StoredRecord } from "../api/client";
import { useSession } from "../api/session";
import { withCases, type Plan } from "../kinds/plans";
import { Problem } from "./Problem";

type Case = StoredRecord<CaseContent>;

/** Creates a plan, or changes the name and the goal of one. */
export function PlanForm(props: { plan?: Plan; cases: Case[]; onClose: () => void }) {
  const { plan, cases, onClose } = props;
  const { api } = useSession();
  const [name, setName] = useState(plan?.name ?? "");
  const [goal, setGoal] = useState(plan?.goal ?? "");
  const [chosen, setChosen] = useState<string[]>([]);
  return (
    <PlanDialog
      title={plan ? `Edit ${plan.name}` : "New test plan"}
      action="Save"
      onClose={onClose}
      onSave={() => {
        const texts = checkedPlan({ name, goal });
        api.changes.changePlan(plan?.id ?? null, (old) => withCases({ ...old, ...texts }, chosen));
      }}
    >
      <TextInput label="Name" isRequired value={name} onChange={setName} />
      <TextArea
        label="Goal"
        description="What this plan proves, or when to run it"
        value={goal}
        onChange={setGoal}
      />
      {!plan && <CasePicker cases={cases} chosen={chosen} onChange={setChosen} />}
    </PlanDialog>
  );
}

/** Puts more cases in a plan. */
export function AddCases(props: { plan: Plan; others: Case[]; onClose: () => void }) {
  const { plan, others, onClose } = props;
  const { api } = useSession();
  const [chosen, setChosen] = useState<string[]>([]);
  const add = chosen.length === 1 ? "Add 1 test case" : `Add ${chosen.length} test cases`;
  return (
    <PlanDialog
      title={`Add test cases to ${plan.name}`}
      action={chosen.length === 0 ? "Add test cases" : add}
      isDisabled={chosen.length === 0}
      onClose={onClose}
      onSave={() => api.changes.changePlan(plan.id, (old) => withCases(old, chosen))}
    >
      <CasePicker cases={others} chosen={chosen} onChange={setChosen} />
    </PlanDialog>
  );
}

function CasePicker(props: {
  cases: Case[];
  chosen: string[];
  onChange: (ids: string[]) => void;
}) {
  const { cases, chosen, onChange } = props;
  return (
    <MultiSelector
      label="Test cases"
      placeholder="Choose test cases"
      hasSearch
      hasClear
      options={cases.map(({ id, content }) => ({ value: id, label: `${id} ${content.title}` }))}
      value={chosen}
      onChange={onChange}
    />
  );
}

interface PlanDialogProps {
  title: string;
  action: string;
  isDisabled?: boolean;
  onClose: () => void;
  /** Throws when it cannot be saved. The dialog then stays open and says why. */
  onSave: () => void;
  children: ReactNode;
}

function PlanDialog(props: PlanDialogProps) {
  const { title, action, isDisabled = false, onClose, onSave, children } = props;
  const [error, setError] = useState<Error | null>(null);
  const submit = (event: FormEvent) => {
    event.preventDefault();
    if (isDisabled) return;
    try {
      onSave();
      onClose();
    } catch (problem) {
      setError(problem as Error);
    }
  };
  return (
    <Dialog isOpen onOpenChange={onClose} purpose="form" width={560}>
      <VStack as="form" gap={4} onSubmit={submit}>
        <DialogHeader title={title} onOpenChange={onClose} />
        {children}
        {error && <Problem title="This was not saved" error={error} />}
        <HStack gap={2} hAlign="end">
          <Button label="Cancel" variant="ghost" onClick={onClose} />
          <Button type="submit" label={action} variant="primary" isDisabled={isDisabled} />
        </HStack>
      </VStack>
    </Dialog>
  );
}
