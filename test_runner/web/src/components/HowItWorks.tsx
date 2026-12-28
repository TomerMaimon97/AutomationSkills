import { Heading } from "@astryxdesign/core/Heading";
import { Icon } from "@astryxdesign/core/Icon";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { Bug, CirclePlay, ClipboardList, FileCode } from "lucide-react";
import { useEffect, useRef, useState } from "react";

const STEPS = [
  { icon: ClipboardList, name: "Test case", text: "Says what to check on a page, and why." },
  { icon: FileCode, name: "Automated test", text: "Checks it with Playwright, under the case's ID." },
  { icon: CirclePlay, name: "Test run", text: "Uploads how every test ended." },
  { icon: Bug, name: "Bug", text: "Records a real defect, linked to the cases that it affects." },
];

/** How the records on this website belong together. */
export function HowItWorks() {
  const list = useRef<HTMLOListElement>(null);
  const [isSeen, setIsSeen] = useState(false);
  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) => {
      if (!entry?.isIntersecting) return;
      setIsSeen(true);
      observer.disconnect();
    });
    if (list.current) observer.observe(list.current);
    return () => observer.disconnect();
  }, []);
  return (
    <section>
      <VStack gap={4}>
        <Heading level={2}>How it works</Heading>
        <ol ref={list} className="how" data-seen={isSeen || undefined}>
          {STEPS.map(({ icon, name, text }) => (
            <li key={name}>
              <span className="how-icon">
                <Icon icon={icon} />
              </span>
              <VStack gap={0}>
                <Text weight="medium">{name}</Text>
                <Text color="secondary">{text}</Text>
              </VStack>
            </li>
          ))}
        </ol>
      </VStack>
    </section>
  );
}
