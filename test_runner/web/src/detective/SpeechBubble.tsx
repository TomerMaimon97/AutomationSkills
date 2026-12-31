import { Button } from "@astryxdesign/core/Button";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { IconButton } from "@astryxdesign/core/IconButton";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { X } from "lucide-react";
import { useEffect, useState } from "react";

import { LESS_MOTION } from "../components/useSteps";
import { useLanguage } from "../language/Language";
import type { Guide } from "./guide";

const KEY = "explained-pages";
/** Milliseconds that the test in the opening of the dashboard plays before the bubble covers it. */
const LIVE_TEST = 11_000;

/** The kinds of page that were explained in this browser. */
function explained(): string[] {
  try {
    return (localStorage.getItem(KEY) ?? "").split(" ");
  } catch {
    return []; // The browser blocks storage.
  }
}

function remember(id: string) {
  const known = explained();
  if (known.includes(id)) return;
  try {
    localStorage.setItem(KEY, [...known, id].join(" ").trim());
  } catch {
    // The page is then explained again at the next visit.
  }
}

/**
 * Whether the bubble is open. It opens by itself on the first visit to each kind of page.
 * A page counts as explained only when the bubble can be seen.
 */
export function useBubble(guide: Guide, isSeen: boolean) {
  const [shown, setShown] = useState({ id: "", isOpen: false });
  const waits = guide.id === "dashboard" && !window.matchMedia(LESS_MOTION).matches;
  if (shown.id !== guide.id) {
    setShown({ id: guide.id, isOpen: !waits && !explained().includes(guide.id) });
  }
  useEffect(() => {
    if (!waits || explained().includes(guide.id)) return;
    const timer = setTimeout(() => setShown({ id: guide.id, isOpen: true }), LIVE_TEST);
    return () => clearTimeout(timer);
  }, [guide.id, waits]);
  useEffect(() => {
    if (isSeen) remember(guide.id);
  }, [guide.id, isSeen]);
  return { isOpen: shown.isOpen, close: () => setShown({ id: guide.id, isOpen: false }) };
}

interface BubbleProps {
  guide: Guide;
  onClose: () => void;
  onAsk: () => void;
}

export function SpeechBubble({ guide, onClose, onAsk }: BubbleProps) {
  const { bubble } = useLanguage().texts.detective;
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape" && !event.defaultPrevented) onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);
  return (
    <>
      <section className="bubble" aria-label={bubble.label(guide.name)}>
        <VStack gap={2}>
          <HStack hAlign="between" vAlign="center">
            <Text weight="medium">{guide.name}</Text>
            <IconButton
              size="sm"
              variant="ghost"
              label={bubble.close}
              icon={<Icon icon={X} size="sm" />}
              onClick={onClose}
            />
          </HStack>
          <Text as="p">{guide.text}</Text>
          <HStack>
            <Button size="sm" label={bubble.ask} onClick={onAsk} />
          </HStack>
        </VStack>
      </section>
      <span className="bubble-tail" />
    </>
  );
}
