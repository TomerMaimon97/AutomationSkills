import { Heading } from "@astryxdesign/core/Heading";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";

import { REPOSITORY } from "../repository";

const FOLDERS = [
  { name: "tests", text: "What to check: UI, API, end-to-end, accessibility, security and load tests." },
  { name: "src", text: "How each page and API works, in one class per page." },
  { name: "utilities", text: "The shared checks, and the only code that touches outside tools." },
  { name: "resources", text: "Test data, and a copy of every test case and bug." },
  { name: "test_runner", text: "This website and its server." },
  { name: ".claude", text: "The AI skills and agents that help plan, write and review the tests." },
];

/** What is in the repository behind this website. */
export function RepositoryFolders() {
  return (
    <VStack gap={3}>
      <Heading level={3}>Inside the repository</Heading>
      <Text color="secondary">
        AutomationSkills is a public Python project, built on pytest and Playwright. Each part has
        one job:
      </Text>
      <ul className="results">
        {FOLDERS.map(({ name, text }) => (
          <li key={name} className="folder">
            <Link color="primary" href={`${REPOSITORY}/tree/main/${name}`}>
              <code>{name}/</code>
            </Link>
            <Text color="secondary">{text}</Text>
          </li>
        ))}
      </ul>
    </VStack>
  );
}
