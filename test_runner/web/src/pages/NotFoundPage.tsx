import { Button } from "@astryxdesign/core/Button";
import { EmptyState } from "@astryxdesign/core/EmptyState";
import { Icon } from "@astryxdesign/core/Icon";
import { Compass } from "lucide-react";

export function NotFoundPage() {
  return (
    <EmptyState
      headingLevel={1}
      icon={<Icon icon={Compass} size="lg" />}
      title="There is no such page"
      description="The address may be mistyped, or the page has moved."
      actions={<Button label="Open test cases" variant="primary" href="/cases" />}
    />
  );
}
