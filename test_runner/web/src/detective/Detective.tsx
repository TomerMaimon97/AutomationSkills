import { Dialog, DialogHeader } from "@astryxdesign/core/Dialog";
import { useMediaQuery } from "@astryxdesign/core/hooks";
import { Icon } from "@astryxdesign/core/Icon";
import { IconButton } from "@astryxdesign/core/IconButton";
import { Minimize2, Pause, Play } from "lucide-react";
import {
  createContext,
  useCallback,
  useContext,
  useLayoutEffect,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { useLocation } from "react-router";

import { useSession } from "../api/session";
import { useLanguage } from "../language/Language";
import type { Failure } from "./aiQuestions";
import { Chat } from "./Chat";
import "./detective.css";
import { guideFor } from "./guide";
import { Owl } from "./Owl";
import { putInside } from "./place";
import { SpeechBubble, useBubble } from "./SpeechBubble";
import { useCarry } from "./useCarry";
import { useWalk } from "./useWalk";

const RESTS = "detective-rests";
const SMALL = "detective-is-small";
/** How long it stands still first, in milliseconds. A bubble needs time to be read. */
const PATIENCE = { silent: 1200, speaking: 6000 };

/** A choice that was made in this browser before. */
function wasChosen(key: string): boolean {
  try {
    return localStorage.getItem(key) === "yes";
  } catch {
    return false; // The browser blocks storage.
  }
}

function keep(key: string, isChosen: boolean) {
  try {
    localStorage.setItem(key, isChosen ? "yes" : "no");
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
  const { texts } = useLanguage();
  const names = texts.detective;
  const guide = guideFor(pathname, texts);
  const owl = useRef<HTMLDivElement>(null);
  const [chat, setChat] = useState<{ on: string; failure: Failure | null } | null>(null);
  const [isWaiting, setIsWaiting] = useState(false);
  const [isResting, setIsResting] = useState(() => wasChosen(RESTS));
  const [isSmall, setIsSmall] = useState(() => wasChosen(SMALL));
  const wasResized = useRef(false);
  const button = useRef<HTMLButtonElement>(null);
  const circle = useRef<HTMLButtonElement>(null);
  const bubble = useBubble(guide, !isSmall);
  const [isWatched, setIsWatched] = useState(false);
  const wantsCalm = useMediaQuery("(prefers-reduced-motion: reduce)");

  // A link in an answer opens another page or list, which should then be in view.
  const isChatting = chat?.on === visit;
  const [facesLeft, setFacesLeft] = useState(true);
  const { carried, endedDrag, handlers } = useCarry(owl, wantsCalm, setFacesLeft);
  const isBusy = wantsCalm || isSmall || isResting || isWatched || isChatting || carried !== null;
  const patience = bubble.isOpen ? PATIENCE.speaking : PATIENCE.silent;
  const walkingPose = useWalk(owl, !isBusy, patience, setFacesLeft);

  const open = (failure: Failure | null) => {
    bubble.close();
    setIsWaiting(false);
    setChat({ on: visit, failure });
  };
  const close = useCallback(() => setChat(null), []);
  const rest = () => {
    keep(RESTS, !isResting);
    setIsResting(!isResting);
  };
  const resize = (toSmall: boolean) => {
    keep(SMALL, toSmall);
    wasResized.current = true;
    setIsWatched(false);
    setIsSmall(toSmall);
  };
  useLayoutEffect(() => {
    if (!wasResized.current || !owl.current) return;
    // He steps out of the circle, so he starts at the left. The focus follows for the keyboard.
    if (!isSmall) putInside(owl.current, "--walked", Infinity);
    (isSmall ? circle : button).current?.focus();
  }, [isSmall]);
  const restLabel = isResting ? names.walk : names.rest;
  return (
    <AskContext value={hasAssistant ? open : null}>
      {children}
      <div className="floor">
        <div
          className="detective"
          ref={owl}
          hidden={isSmall}
          onPointerEnter={() => setIsWatched(true)}
          onPointerLeave={() => setIsWatched(false)}
          // Only for the keyboard: a click also leaves the focus here, and he should then walk on.
          onKeyUp={(event) => event.key === "Tab" && setIsWatched(true)}
          onBlur={() => setIsWatched(false)}
        >
          {bubble.isOpen && !isSmall && carried !== "held" && carried !== "fall" && (
            <SpeechBubble guide={guide} onClose={bubble.close} onAsk={() => open(null)} />
          )}
          <button
            type="button"
            ref={button}
            className="detective-button"
            aria-label={names.ask}
            data-faces-left={facesLeft || undefined}
            onClick={(event) => !endedDrag(event.detail) && open(null)}
            {...handlers}
          >
            <Owl pose={carried ?? walkingPose} />
          </button>
          <div className="detective-tools">
            <div className="detective-tool">
              <IconButton
                size="sm"
                variant="ghost"
                label={names.shrink}
                tooltip={names.shrink}
                icon={<Icon icon={Minimize2} size="xsm" />}
                onClick={() => resize(true)}
              />
            </div>
            <div className="detective-tool detective-pause">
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
        {isSmall && (
          <button
            type="button"
            ref={circle}
            className="detective-circle"
            aria-label={names.bringBack}
            title={names.bringBack}
            onClick={() => resize(false)}
          >
            <Owl pose="rest" />
          </button>
        )}
      </div>
      <Dialog
        isOpen={isChatting}
        onOpenChange={close}
        width="min(28rem, calc(100vw - 2rem))"
        maxHeight="90dvh"
        position={{ bottom: 16, end: 16 }}
      >
        <DialogHeader
          title={names.name}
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
