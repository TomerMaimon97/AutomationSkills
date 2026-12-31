import { Fragment, type ReactNode } from "react";

/** A text with elements, such as links, in its `{name}` places, wherever a language puts them. */
export function Filled({ text, parts }: { text: string; parts: Record<string, ReactNode> }) {
  return text
    .split(/\{(\w+)\}/)
    .map((part, index) => <Fragment key={index}>{index % 2 ? parts[part] : part}</Fragment>);
}
