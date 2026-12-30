import { Dialog, DialogHeader } from "@astryxdesign/core/Dialog";
import { useMediaQuery } from "@astryxdesign/core/hooks";
import { Icon } from "@astryxdesign/core/Icon";
import { IconButton } from "@astryxdesign/core/IconButton";
import { Pause, Play } from "lucide-react";
import { createContext, useCallback, useContext, useRef, useState, type ReactNode } from "react";
import { useLocation } from "react-router";

import { useSession } from "../api/session";
import type { Failure } from "./aiQuestions";
import { Chat } from "./Chat";
import "./detective.css";
import { guideFor } from "./guide";
import { Owl } from "./Owl";
import { SpeechBubble, useBubble } from "./SpeechBubble";
import { useWalk } from "./useWalk";

const NAME = "Inspector Hoot";
const KEY = "detective-rests";

function wasResting(): boolean {
  try {
    return localStorage.getItem(KEY) === "yes";
  } catch {
    return false; // The browser blocks storage.
  }
}

function keep(isResting: boolean) {
  try {
    localStorage.setItem(KEY, isResting ? "yes" : "no");
  } catch {
    // The choice then lasts until the page is loaded again.
  }
}

const AskContext = createContext<((failure: Failure) => void) | null>(null);

/** Opens the AI for one failed test. There is none when the server has no AI. */
export function useAsk() {
  return useContext(AskContext);
}

/** Puts the detective on every page: the owl, its speech bubble and the chat. */
export function DetectiveProvider({ children }: { children: ReactNode }) {
  const { hasAssistant } = useSession();
  const { pathname, key: visit } = useLocation();
  const guide = guideFor(pathname);
  const bubble = useBubble(guide);
  const owl = useRef<HTMLDivElement>(null);
  const [chat, setChat] = useState<{ on: string; failure: Failure | null } | null>(null);
  const [isWaiting, setIsWaiting] = useState(false);
  const [isResting, setIsResting] = useState(wasResting);
  const [isWatched, setIsWatched] = useState(false);
  const wantsCalm = useMediaQuery("(prefers-reduced-motion: reduce)");

  // A link in an answer opens another page or list, which should then be in view.
  const isChatting = chat?.on === visit;
  const mayMove = !(wantsCalm || isResting || isWatched || isChatting || bubble.isOpen);
  const { pose, facesLeft } = useWalk(owl, mayMove);

  const open = (failure: Failure | null) => {
    bubble.close();
    setIsWaiting(false);
    setChat({ on: visit, failure });
  };
  const close = useCallback(() => setChat(null), []);
  const rest = () => {
    keep(!isResting);
    setIsResting(!isResting);
  };
  const restLabel = isResting ? `Let ${NAME} walk` : `Let ${NAME} rest`;
  return (
    <AskContext value={hasAssistant ? open : null}>
      {children}
      <div className="floor">
        <div
          className="detective"
          ref={owl}
          onPointerEnter={() => setIsWatched(true)}
          onPointerLeave={() => setIsWatched(false)}
          onFocus={() => setIsWatched(true)}
          onBlur={() => setIsWatched(false)}
        >
          {bubble.isOpen && (
            <SpeechBubble guide={guide} onClose={bubble.close} onAsk={() => open(null)} />
          )}
          <button
            type="button"
            className="detective-button"
            aria-label={`Ask ${NAME}`}
            data-faces-left={facesLeft || undefined}
            onClick={() => open(null)}
          >
            <Owl pose={pose} />
          </button>
          <div className="detective-pause">
            <IconButton
              size="sm"
              variant="ghost"
              label={restLabel}
              tooltip={restLabel}
              icon={<Icon icon={isResting ? Play : Pause} size="xsm" />}
              onClick={rest}
            />
          </div>
        </div>
      </div>
      <Dialog
        isOpen={isChatting}
        onOpenChange={close}
        width="min(28rem, calc(100vw - 2rem))"
        maxHeight="90dvh"
        position={{ bottom: 16, end: 16 }}
      >
        <DialogHeader
          title={NAME}
          startContent={
            <div className="portrait">
              <Owl pose={isWaiting ? "think" : "rest"} />
            </div>
          }
          onOpenChange={close}
        />
        {chat && (
          // The key starts afresh for another test.
          <Chat
            key={`${chat.on} ${chat.failure?.result ?? ""}`}
            guide={guide}
            pathname={pathname}
            failure={chat.failure}
            onWaiting={setIsWaiting}
          />
        )}
      </Dialog>
    </AskContext>
  );
}
