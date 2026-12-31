import { Icon } from "@astryxdesign/core/Icon";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { Bug, CirclePlay, ClipboardList, FileCode } from "lucide-react";

import { useSite } from "../api/site";
import { useLanguage } from "../language/Language";
import { useSeen } from "./useSeen";

const STEPS = [
  { icon: ClipboardList, id: "case", path: "/cases" },
  { icon: FileCode, id: "test", path: "/plans" },
  { icon: CirclePlay, id: "run", path: "/runs" },
  { icon: Bug, id: "bug", path: "/bugs" },
] as const;

/** How the records on this website belong together. */
export function HowItWorks() {
  const { ref, isSeen } = useSeen<HTMLOListElement>();
  const { onSite } = useSite();
  const { steps } = useLanguage().texts.dashboard.howItWorks;
  return (
    <ol ref={ref} className="how" data-seen={isSeen || undefined}>
      {STEPS.map(({ icon, id, path }) => (
        <li key={id}>
          <span className="how-icon">
            <Icon icon={icon} />
          </span>
          <VStack gap={0}>
            <Link color="primary" weight="medium" href={onSite(path)}>
              {steps[id].name}
            </Link>
            <Text color="secondary">{steps[id].text}</Text>
          </VStack>
        </li>
      ))}
    </ol>
  );
}
