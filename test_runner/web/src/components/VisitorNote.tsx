import { AlertDialog } from "@astryxdesign/core/AlertDialog";
import { Button } from "@astryxdesign/core/Button";
import { HStack } from "@astryxdesign/core/HStack";
import { Text } from "@astryxdesign/core/Text";
import { useState } from "react";

import { useSession } from "../api/session";
import { useChanges } from "../api/useChanges";

/** Says where changes go. With `onUndone` it can also undo them, and then calls it. */
export function VisitorNote({ onUndone }: { onUndone?: () => void }) {
  const { api } = useSession();
  const { hasAny } = useChanges();
  const [isAsking, setIsAsking] = useState(false);
  return (
    <HStack gap={3} vAlign="center" wrap="wrap">
      <Text color="secondary">
        This is an example website. Your changes are saved only in this browser, and nobody else
        sees them.
      </Text>
      {onUndone && hasAny && (
        <Button size="sm" label="Undo all my changes" onClick={() => setIsAsking(true)} />
      )}
      {onUndone && (
        <AlertDialog
          isOpen={isAsking}
          onOpenChange={setIsAsking}
          title="Undo all your changes?"
          description="Everything that you added, changed or removed in this browser goes back to how it was: test cases, bugs and test plans."
          actionLabel="Undo everything"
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
