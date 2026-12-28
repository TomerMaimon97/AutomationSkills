import { HStack } from "@astryxdesign/core/HStack";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";

import type { Content, StoredRecord } from "../api/client";
import { words, type Column, type Field, type Option } from "../kinds/kind";

/** Only values that need attention or are finished get a colour. */
const COLORS: Record<string, "green" | "orange" | "red"> = {
  automated: "green",
  fixed: "green",
  high: "orange",
  critical: "red",
};

/** Read a field by the name that the kind gives it. */
export function read(content: Content, name: string): unknown {
  return (content as unknown as Record<string, unknown>)[name];
}

export function label(value: string, options?: Option[]): string {
  return options?.find((option) => option.value === value)?.label ?? words(value);
}

export function automation(record: StoredRecord<Content>): string {
  if (record.linked_test) return "automated";
  return read(record.content, "automation_plan") === "planned" ? "planned" : "not_automated";
}

/** The value of one field on the page of a record. */
export function FieldValue({ field, value }: { field: Field; value: unknown }) {
  if (Array.isArray(value)) {
    return value.length === 0 ? (
      <Text color="secondary">None</Text>
    ) : (
      <HStack gap={1} wrap="wrap">
        {value.map((item: string) => (
          <Item key={item} field={field.name} value={item} text={label(item, field.options)} />
        ))}
      </HStack>
    );
  }
  const text = String(value ?? "");
  return <Text>{field.options ? label(text, field.options) : text}</Text>;
}

function Item({ field, value, text }: { field: string; value: string; text: string }) {
  if (field === "test_cases") {
    return (
      <Link type="code" href={`/cases/${value}`}>
        {value}
      </Link>
    );
  }
  if (field === "requirements") return <Text type="code">{value}</Text>;
  return <Token size="sm" label={field === "tags" ? value : text} />;
}

/** One cell of the list. A value with a filter lists the records that share it. */
export function Cell(props: {
  record: StoredRecord<Content>;
  column: Column;
  options?: Option[];
  onFilter: (name: string, value: string) => string;
}) {
  const { record, column, options, onFilter } = props;
  const value =
    column.name === "automation" ? automation(record) : read(record.content, column.name);
  if (Array.isArray(value)) {
    return (
      <HStack gap={1} wrap="wrap">
        {value.map((item: string) =>
          column.filter ? (
            <Token key={item} size="sm" label={item} href={onFilter(column.filter, item)} />
          ) : (
            <Item key={item} field={column.name} value={item} text={item} />
          ),
        )}
      </HStack>
    );
  }
  const text = String(value);
  if (column.filter) {
    return (
      <Link color="primary" href={onFilter(column.filter, text)}>
        {options ? label(text, options) : text}
      </Link>
    );
  }
  const color = COLORS[text];
  return color ? (
    <Token size="sm" color={color} label={label(text, options)} />
  ) : (
    label(text, options)
  );
}
