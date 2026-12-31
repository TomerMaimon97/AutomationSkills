import { Heading } from "@astryxdesign/core/Heading";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";

import { useLanguage } from "../language/Language";
import { REPOSITORY } from "../repository";

const FOLDERS = ["tests", "src", "utilities", "resources", "test_runner", ".claude"] as const;

/** What is in the repository behind this website. */
export function RepositoryFolders() {
  const { code } = useLanguage().texts.dashboard;
  return (
    <VStack gap={3}>
      <Heading level={3}>{code.foldersTitle}</Heading>
      <Text color="secondary">{code.foldersText}</Text>
      <ul className="results">
        {FOLDERS.map((name) => (
          <li key={name} className="folder">
            <Link color="primary" href={`${REPOSITORY}/tree/main/${name}`}>
              <code dir="ltr">{name}/</code>
            </Link>
            <Text color="secondary">{code.folders[name]}</Text>
          </li>
        ))}
      </ul>
    </VStack>
  );
}
