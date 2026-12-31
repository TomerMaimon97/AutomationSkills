import { Button } from "@astryxdesign/core/Button";
import { EmptyState } from "@astryxdesign/core/EmptyState";
import { Icon } from "@astryxdesign/core/Icon";
import { Compass } from "lucide-react";

import { useLanguage } from "../language/Language";

export function NotFoundPage() {
  const { notFound } = useLanguage().texts.shell;
  return (
    <EmptyState
      headingLevel={1}
      icon={<Icon icon={Compass} size="lg" />}
      title={notFound.title}
      description={notFound.text}
      actions={<Button label={notFound.openCases} variant="primary" href="/cases" />}
    />
  );
}
