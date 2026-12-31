import { Icon } from "@astryxdesign/core/Icon";
import { VisuallyHidden } from "@astryxdesign/core/VisuallyHidden";
import { Sparkle } from "lucide-react";
import { useEffect, useState } from "react";

import { useLanguage } from "../language/Language";

/** When each text appears, in milliseconds. The server does not tell how far the AI is. */
const STAGES = [
  { name: "reading", from: 0 },
  { name: "looking", from: 4_000 },
  { name: "writing", from: 10_000 },
  { name: "still", from: 20_000 },
] as const;

/** Shown while the AI works: a text with a light passing over it, above the lines of an answer. */
export function Thinking() {
  const { thinking } = useLanguage().texts.detective.chat;
  const [stage, setStage] = useState<(typeof STAGES)[number]["name"]>("reading");
  useEffect(() => {
    const timers = STAGES.map(({ name, from }) => setTimeout(() => setStage(name), from));
    return () => timers.forEach(clearTimeout);
  }, []);

  return (
    <div className="thinking">
      {/* The conversation is read aloud as it changes, so this says it once. */}
      <VisuallyHidden>{thinking.label}</VisuallyHidden>
      <div className="thinking-now" aria-hidden="true">
        <span className="thinking-star">
          <Icon icon={Sparkle} size="sm" color="inherit" />
        </span>
        <span className="thinking-text" key={stage}>
          {thinking[stage]}
        </span>
      </div>
      <div className="thinking-lines" aria-hidden="true">
        <span />
        <span />
        <span />
      </div>
    </div>
  );
}
