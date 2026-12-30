import { Button } from "@astryxdesign/core/Button";
import { Heading } from "@astryxdesign/core/Heading";
import { HStack } from "@astryxdesign/core/HStack";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";

import { useSite } from "../api/site";
import { REPOSITORY } from "../repository";

const FOLDERS = [
  { name: "tests", text: "What to check: UI, API, end-to-end, accessibility and load tests." },
  { name: "src", text: "How each page and API works, in one class per page." },
  { name: "utilities", text: "The shared checks, and the only code that touches outside tools." },
  { name: "resources", text: "Test data, and a copy of every test case and bug." },
  { name: "test_runner", text: "This website and its server." },
  { name: ".claude", text: "The AI skills and agents that help plan, write and review the tests." },
];

/** What this website is, and what is in the repository behind it. */
export function Introduction() {
  const { onSite } = useSite();
  return (
    <div className="introduction">
      <VStack gap={5}>
        <Heading level={1} className="headline" textWrap="balance">
          Tomer’s test automation, on display
        </Heading>
        <VStack gap={3}>
          <Text type="large" weight="normal">
            This website is the window into Tomer’s automation repository. It connects the test
            cases, the automated tests that check them, the results of their runs and the bugs they
            find, so you can see what the automation does and how it works.
          </Text>
          <Text color="secondary">
            The tests open real web shops, search, log in, fill carts and check the answers of the
            API, much as a careful customer would.
          </Text>
        </VStack>
        <HStack gap={2} wrap="wrap">
          <Button label="See the code on GitHub" variant="primary" href={REPOSITORY} />
          <Button label="Watch a demo launch" href={onSite("/launcher")} />
          <Button label="About Tomer" href={onSite("/about")} />
        </HStack>
      </VStack>
      <section>
        <VStack gap={3}>
          <Heading level={2}>Inside the repository</Heading>
          <Text color="secondary">
            AutomationSkills is a public Python project, built on pytest and Playwright. Each part
            has one job:
          </Text>
          <ul className="results arriving">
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
      </section>
    </div>
  );
}
