import { Button } from "@astryxdesign/core/Button";
import { FormLayout } from "@astryxdesign/core/FormLayout";
import { HStack } from "@astryxdesign/core/HStack";
import { MultiSelector } from "@astryxdesign/core/MultiSelector";
import { Selector } from "@astryxdesign/core/Selector";
import { Text } from "@astryxdesign/core/Text";
import { TextArea } from "@astryxdesign/core/TextArea";
import { TextInput } from "@astryxdesign/core/TextInput";
import { VStack } from "@astryxdesign/core/VStack";
import { useState, type FormEvent } from "react";

import { ApiError, type CaseStep, type Content } from "../api/client";
import { useSession } from "../api/session";
import type { Field, Kind } from "../kinds/kind";
import { Problem } from "./Problem";
import { read } from "./Value";

interface RecordFormProps<C extends Content> {
  kind: Kind<C>;
  initial: C;
  cancelHref: string;
  onSave: (content: C) => Promise<void>;
  onReload?: () => void;
}

/** The form that creates and edits a record. The server checks what is entered. */
export function RecordForm<C extends Content>(props: RecordFormProps<C>) {
  const { kind, initial, cancelHref, onSave, onReload } = props;
  const { canEdit } = useSession();
  const [content, setContent] = useState(initial);
  const [error, setError] = useState<Error | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    // A second press must not create a second record.
    if (isSaving) return;
    setIsSaving(true);
    setError(null);
    try {
      await onSave(content);
    } catch (problem) {
      setError(problem as Error);
      setIsSaving(false);
    }
  };

  if (!canEdit) return <Text>Only the owner of this site can change its records.</Text>;
  const isConflict = error instanceof ApiError && error.status === 409;
  return (
    <VStack as="form" gap={5} maxWidth={720} onSubmit={submit}>
      <FormLayout defaultOptionality="optional">
        {kind.fields.map((field) => (
          <Input
            key={field.name}
            field={field}
            value={read(content, field.name)}
            onChange={(value) => setContent((old) => ({ ...old, [field.name]: value }))}
          />
        ))}
      </FormLayout>
      {error && (
        <Problem
          title="This was not saved"
          error={error}
          action={
            isConflict && onReload
              ? { label: "Reload and lose my changes", onClick: onReload }
              : undefined
          }
        />
      )}
      <HStack gap={2}>
        <Button type="submit" variant="primary" label="Save" isLoading={isSaving} />
        <Button label="Cancel" href={cancelHref} />
      </HStack>
    </VStack>
  );
}

interface InputProps {
  field: Field;
  value: unknown;
  onChange: (value: unknown) => void;
}

function Input({ field, value, onChange }: InputProps) {
  const shared = { label: field.label, description: field.help, isRequired: field.isRequired };
  switch (field.type) {
    case "line":
      return <TextInput {...shared} value={String(value ?? "")} onChange={onChange} />;
    case "text":
      return <TextArea {...shared} value={String(value ?? "")} onChange={onChange} />;
    case "choice":
      return (
        <Selector
          {...shared}
          options={field.options ?? []}
          value={String(value ?? field.options?.[0]?.value)}
          onChange={onChange}
        />
      );
    case "choices":
      return (
        <MultiSelector
          {...shared}
          options={field.options ?? []}
          triggerDisplay="labels"
          value={(value as string[] | undefined) ?? []}
          onChange={(chosen) => onChange(chosen)}
        />
      );
    case "words":
      return <WordsInput field={field} value={value} onChange={onChange} />;
    case "steps":
      return <StepsInput steps={(value as CaseStep[] | undefined) ?? []} onChange={onChange} />;
  }
}

/** Keeps the text as it is typed, so that a comma does not disappear at once. */
function WordsInput({ field, value, onChange }: InputProps) {
  const [text, setText] = useState(((value as string[] | undefined) ?? []).join(", "));
  return (
    <TextInput
      label={field.label}
      description={field.help}
      value={text}
      onChange={(typed) => {
        setText(typed);
        onChange(typed.split(",").flatMap((word) => word.trim() || []));
      }}
    />
  );
}

function StepsInput(props: { steps: CaseStep[]; onChange: (steps: CaseStep[]) => void }) {
  const { steps, onChange } = props;
  const change = (index: number, part: Partial<CaseStep>) =>
    onChange(steps.map((step, at) => (at === index ? { ...step, ...part } : step)));
  return (
    <VStack gap={3} hAlign="stretch">
      <Text type="label">Steps</Text>
      {steps.map((step, index) => (
        <HStack key={index} gap={2} vAlign="end" wrap="wrap">
          <TextArea
            label={`Step ${index + 1}: action`}
            rows={2}
            width={270}
            value={step.action}
            onChange={(action) => change(index, { action })}
          />
          <TextArea
            label={`Step ${index + 1}: expected result`}
            rows={2}
            width={270}
            value={step.expected}
            onChange={(expected) => change(index, { expected })}
          />
          <Button
            label={`Remove step ${index + 1}`}
            variant="ghost"
            onClick={() => onChange(steps.filter((_, at) => at !== index))}
          >
            Remove
          </Button>
        </HStack>
      ))}
      <HStack>
        <Button
          label="Add a step"
          onClick={() => onChange([...steps, { action: "", expected: "" }])}
        />
      </HStack>
    </VStack>
  );
}
