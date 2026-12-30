import { Heading } from "@astryxdesign/core/Heading";
import { Icon } from "@astryxdesign/core/Icon";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { Bug, CirclePlay, ClipboardList, FileCode } from "lucide-react";

import { useSite } from "../api/site";
import { useSeen } from "./useSeen";

const STEPS = [
  { icon: ClipboardList, name: "Test case", path: "/cases", text: "Says what to check on a page, and why." },
  { icon: FileCode, name: "Automated test", path: "/plans", text: "Checks it with Playwright, under the case's ID." },
  { icon: CirclePlay, name: "Test run", path: "/runs", text: "Uploads how every test ended." },
  { icon: Bug, name: "Bug", path: "/bugs", text: "Records a real defect, linked to the cases that it affects." },
];

/** How the records on this website belong together. */
export function HowItWorks() {
  const { ref, isSeen } = useSeen<HTMLOListElement>();
  const { onSite } = useSite();
  return (
    <section>
      <VStack gap={4}>
        <Heading level={2}>How it works</Heading>
        <ol ref={ref} className="how" data-seen={isSeen || undefined}>
          {STEPS.map(({ icon, name, path, text }) => (
            <li key={name}>
              <span className="how-icon">
                <Icon icon={icon} />
              </span>
              <VStack gap={0}>
                <Link color="primary" weight="medium" href={onSite(path)}>
                  {name}
                </Link>
                <Text color="secondary">{text}</Text>
              </VStack>
            </li>
          ))}
        </ol>
      </VStack>
    </section>
  );
}
