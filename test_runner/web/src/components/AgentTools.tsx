import { Heading } from "@astryxdesign/core/Heading";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";

import { useLanguage } from "../language/Language";

const GROUPS = [
  {
    id: "review",
    tools: [
      "list_runs",
      "read_run",
      "list_test_plans",
      "list_test_cases",
      "read_test_case",
      "list_bugs",
      "read_bug",
    ],
  },
  {
    id: "analyse",
    tools: [
      "analyse_failure",
      "compare_runs",
      "find_gaps",
    ],
  },
  {
    id: "create",
    tools: [
      "create_test_case",
      "create_bug",
      "create_test_plan",
      "start_run",
    ],
  },
] as const;

/** The tools of the MCP server in test_runner/mcp, and the two that it does not have yet. */
export function AgentTools() {
  const { agents } = useLanguage().texts.integrations;
  return (
    <div className="agent-tools">
      {GROUPS.map(({ id, tools }) => (
        <VStack key={id} gap={2}>
          <Heading level={3}>{agents.toolGroups[id]}</Heading>
          <ul className="results">
            {tools.map((tool) => (
              <li key={tool}>
                <code dir="ltr">{tool}</code>
                <Text as="p" color="secondary">
                  {agents.tools[tool]}
                </Text>
              </li>
            ))}
          </ul>
        </VStack>
      ))}
    </div>
  );
}
