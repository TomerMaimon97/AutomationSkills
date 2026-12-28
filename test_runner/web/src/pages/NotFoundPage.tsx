import { Button } from "@astryxdesign/core/Button";
import { EmptyState } from "@astryxdesign/core/EmptyState";

export function NotFoundPage() {
  return (
    <EmptyState
      headingLevel={1}
      title="There is no such page"
      description="The address may be mistyped, or the page has moved."
      actions={<Button label="Open test cases" variant="primary" href="/cases" />}
    />
  );
}
