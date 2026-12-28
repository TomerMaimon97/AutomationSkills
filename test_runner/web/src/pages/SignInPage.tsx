import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { useState } from "react";

import { useSession, type Provider } from "../api/session";
import { Problem } from "../components/Problem";

export function SignInPage() {
  const { isSignedIn, canEdit, isLocal, signIn } = useSession();
  const [error, setError] = useState<Error | null>(null);
  const start = (provider: Provider) => async () => {
    setError(null);
    await signIn(provider).catch((problem: Error) => setError(problem));
  };
  return (
    <VStack gap={4} hAlign="start" maxWidth={560}>
      <Heading level={1}>{isSignedIn ? "You are signed in" : "Sign in"}</Heading>
      <Text>
        {canEdit
          ? "You own this site, so you can change test cases and bugs."
          : "Everyone can read test cases and bugs. Only the owner of this site can change them."}
      </Text>
      {!isSignedIn && (
        <HStack gap={2} wrap="wrap">
          {isLocal ? (
            <Button
              label="Sign in on this computer"
              variant="primary"
              clickAction={start("google")}
            />
          ) : (
            <>
              <Button label="Continue with Google" clickAction={start("google")} />
              <Button label="Continue with GitHub" clickAction={start("github")} />
            </>
          )}
        </HStack>
      )}
      {error && <Problem title="You are not signed in" error={error} />}
      {isSignedIn && <Button label="Open test cases" variant="primary" href="/cases" />}
    </VStack>
  );
}
