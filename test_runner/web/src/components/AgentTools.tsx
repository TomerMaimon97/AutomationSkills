import { Heading } from "@astryxdesign/core/Heading";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";

const GROUPS = [
  {
    name: "Review",
    tools: [
      { name: "list_runs", text: "Finds the latest runs of a site." },
      { name: "list_test_plans", text: "Shows each plan and how much of it is automated." },
      { name: "list_test_cases", text: "Finds cases by site, page or tag." },
      { name: "list_bugs", text: "Finds the bugs of a page or a test case." },
    ],
  },
  {
    name: "Analyse",
    tools: [
      { name: "analyse_failure", text: "Says whether the site, the test or the environment failed." },
      { name: "compare_runs", text: "Shows what is new since an earlier run." },
      { name: "find_gaps", text: "Lists requirements that no test covers." },
    ],
  },
  {
    name: "Create",
    tools: [
      { name: "create_test_plan", text: "Groups cases into a new plan." },
      { name: "create_test_case", text: "Adds a case with its steps." },
      { name: "create_bug", text: "Records a defect, linked to its cases." },
      { name: "start_run", text: "Runs a plan on a chosen environment." },
    ],
  },
];

/** What an agent could do through the MCP server of the demo. */
export function AgentTools() {
  return (
    <div className="agent-tools">
      {GROUPS.map(({ name, tools }) => (
        <VStack key={name} gap={2}>
          <Heading level={3}>{name}</Heading>
          <ul className="results">
            {tools.map((tool) => (
              <li key={tool.name}>
                <code>{tool.name}</code>
                <Text as="p" color="secondary">
                  {tool.text}
                </Text>
              </li>
            ))}
          </ul>
        </VStack>
      ))}
    </div>
  );
}
