import { AlertDialog } from "@astryxdesign/core/AlertDialog";
import { Button } from "@astryxdesign/core/Button";
import { HStack } from "@astryxdesign/core/HStack";
import { Text } from "@astryxdesign/core/Text";
import { useState } from "react";

import { useSession } from "../api/session";
import { useChanges } from "../api/useChanges";
import { useLanguage } from "../language/Language";

/** Says where changes go. With `onUndone` it can also undo them, and then calls it. */
export function VisitorNote({ onUndone }: { onUndone?: () => void }) {
  const { api } = useSession();
  const { visitor } = useLanguage().texts.records;
  const { hasAny } = useChanges();
  const [isAsking, setIsAsking] = useState(false);
  return (
    <HStack gap={3} vAlign="center" wrap="wrap">
      <Text color="secondary">{visitor.note}</Text>
      {onUndone && hasAny && (
        <Button size="sm" label={visitor.undo} onClick={() => setIsAsking(true)} />
      )}
      {onUndone && (
        <AlertDialog
          isOpen={isAsking}
          onOpenChange={setIsAsking}
          title={visitor.undoTitle}
          description={visitor.undoText}
          actionLabel={visitor.undoAction}
          onAction={() => {
            api.changes.undoAll();
            setIsAsking(false);
            onUndone();
          }}
        />
      )}
    </HStack>
  );
}
