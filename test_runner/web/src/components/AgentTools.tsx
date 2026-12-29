import { Heading } from "@astryxdesign/core/Heading";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";

const GROUPS = [
  {
    name: "Review",
    tools: [
      { name: "list_runs", text: "Finds the latest runs of a site." },
      { name: "read_run", text: "Shows what did not pass in a run, and the recorded bugs." },
      { name: "list_test_plans", text: "Shows each plan and how much of it is automated." },
      { name: "list_test_cases", text: "Finds cases by title, site, page or level." },
      { name: "read_test_case", text: "Shows one case with its steps." },
      { name: "list_bugs", text: "Finds the bugs of a page or a test case." },
      { name: "read_bug", text: "Shows one bug and how to reproduce it." },
    ],
  },
  {
    name: "Analyse",
    tools: [
      { name: "analyse_failure", text: "Collects what is known about a failed test." },
      { name: "compare_runs", text: "Shows what is new since the run before." },
      { name: "find_gaps", text: "Lists requirements that no test covers." },
    ],
  },
  {
    name: "Create",
    tools: [
      { name: "create_test_case", text: "Adds a case with its steps." },
      { name: "create_bug", text: "Records a defect, linked to its cases." },
      { name: "create_test_plan", text: "Planned: groups cases into a new plan." },
      { name: "start_run", text: "Planned: runs a plan on a chosen environment." },
    ],
  },
];

/** The tools of the MCP server in test_runner/mcp, and the two that it does not have yet. */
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
