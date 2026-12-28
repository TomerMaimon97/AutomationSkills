import { Button } from "@astryxdesign/core/Button";
import { Dialog, DialogHeader } from "@astryxdesign/core/Dialog";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { TextArea } from "@astryxdesign/core/TextArea";
import { VStack } from "@astryxdesign/core/VStack";
import { Sparkles } from "lucide-react";
import { createContext, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import { useLocation } from "react-router";

import type { AssistantAnswer, AssistantQuestion } from "../api/client";
import { useSession } from "../api/session";
import { useSite } from "../api/site";
import { SITES } from "../kinds/kind";
import { Problem } from "./Problem";
import { label as nameOf } from "./Value";

const LONGEST_QUESTION = 500;

/** One test of a run, which the visitor asks about. */
interface Failure {
  runId: number;
  /** The place of the test in the run, counted from 1. */
  result: number;
  title: string;
}

interface ReadyQuestion {
  topic: AssistantQuestion["topic"];
  label: string;
}

const ABOUT_A_RUN: ReadyQuestion[] = [
  { topic: "run_summary", label: "Summarise this run" },
  { topic: "run_priorities", label: "Which failures matter most?" },
  { topic: "run_changes", label: "What changed since the last run?" },
];
const ABOUT_A_FAILURE: ReadyQuestion[] = [
  { topic: "failure_cause", label: "Why did this fail?" },
  { topic: "failure_known", label: "Is this a known bug?" },
];

const ABOUT_THE_SITE: ReadyQuestion[] = [
  { topic: "question", label: "What needs attention first?" },
  { topic: "question", label: "Which pages need more tests?" },
];

const AskContext = createContext<((failure: Failure) => void) | null>(null);

/** Opens the assistant for one failed test. There is none when the site has no assistant. */
export function useAsk() {
  return useContext(AskContext);
}

/** Puts the AI button on every page. Without an AI on the server there is no button. */
export function AssistantProvider({ children }: { children: ReactNode }) {
  const { hasAssistant } = useSession();
  const { pathname } = useLocation();
  const [isOpen, setIsOpen] = useState(false);
  const [failure, setFailure] = useState<Failure | null>(null);
  if (!hasAssistant) return children;

  const open = (about: Failure | null) => {
    setFailure(about);
    setIsOpen(true);
  };
  return (
    <AskContext value={open}>
      {children}
      <div className="assistant-button">
        <Button
          label="Ask AI"
          icon={<Icon icon={Sparkles} size="sm" color="inherit" />}
          variant="primary"
          onClick={() => open(null)}
        />
      </div>
      <Dialog
        isOpen={isOpen}
        onOpenChange={setIsOpen}
        width="min(28rem, calc(100vw - 2rem))"
        maxHeight="80dvh"
        position={{ bottom: 16, end: 16 }}
      >
        <DialogHeader title="Ask AI about the tests" onOpenChange={setIsOpen} />
        {/* The key starts afresh on another page or for another test. */}
        <Conversation
          key={`${pathname} ${failure?.result ?? ""}`}
          pathname={pathname}
          failure={failure}
        />
      </Dialog>
    </AskContext>
  );
}

/** What the page shows, in the form that the server expects. */
function subject(pathname: string, failure: Failure | null): Omit<AssistantQuestion, "topic"> {
  const text = "";
  if (failure) return { text, run_id: failure.runId, result: failure.result };
  const [, kind, id] = pathname.split("/");
  if (kind === "runs" && Number(id)) return { text, run_id: Number(id) };
  if ((kind === "cases" || kind === "bugs") && id && id !== "new") return { text, record_id: id };
  return { text };
}

function Conversation({ pathname, failure }: { pathname: string; failure: Failure | null }) {
  const { api } = useSession();
  const { site } = useSite();
  const [text, setText] = useState("");
  const [asked, setAsked] = useState<{ label: string; question: AssistantQuestion } | null>(null);
  const [answer, setAnswer] = useState<AssistantAnswer | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const request = useRef<AbortController | null>(null);
  useEffect(() => () => request.current?.abort(), []);

  const about = subject(pathname, failure);
  const ready = failure
    ? ABOUT_A_FAILURE
    : about.run_id
      ? ABOUT_A_RUN
      : about.record_id
        ? []
        : ABOUT_THE_SITE;
  // The server's own topics have their own text. Other questions name the chosen site.
  const written = (topic: ReadyQuestion["topic"], label: string) =>
    topic !== "question" ? "" : site ? `${label} Only about ${nameOf(site, SITES)}.` : label;
  const isWaiting = asked !== null && !answer && !error;

  const ask = (label: string, question: AssistantQuestion) => {
    request.current?.abort();
    const current = new AbortController();
    request.current = current;
    setAsked({ label, question });
    setAnswer(null);
    setError(null);
    api.post<AssistantAnswer>("/api/assistant", question, current.signal).then(
      (written) => {
        if (!current.signal.aborted) setAnswer(written);
      },
      (problem: Error) => {
        if (!current.signal.aborted) setError(problem);
      },
    );
  };
  const submit = (event: React.FormEvent) => {
    event.preventDefault();
    const typed = text.trim();
    if (typed && !isWaiting) ask(typed, { ...about, topic: "question", text: typed });
  };

  return (
    <VStack gap={4}>
      {failure && <Text weight="medium">{failure.title}</Text>}
      {ready.length > 0 && (
        <HStack gap={2} wrap="wrap">
          {ready.map(({ topic, label }) => (
            <Button
              key={label}
              size="sm"
              label={label}
              isDisabled={isWaiting}
              onClick={() => ask(label, { ...about, topic, text: written(topic, label) })}
            />
          ))}
        </HStack>
      )}
      <div role="status" aria-busy={isWaiting}>
        {asked && !error && (
          <VStack gap={2}>
            <Text weight="medium">{asked.label}</Text>
            {answer ? (
              <Answer answer={answer} />
            ) : (
              <Text color="secondary">Reading the results. This can take half a minute.</Text>
            )}
          </VStack>
        )}
      </div>
      {error && asked && (
        <Problem
          title="There is no answer"
          error={error}
          action={{ label: "Try again", onClick: () => ask(asked.label, asked.question) }}
        />
      )}
      <VStack as="form" gap={2} onSubmit={submit}>
        <TextArea
          label="Your question"
          rows={2}
          maxLength={LONGEST_QUESTION}
          value={text}
          onChange={setText}
        />
        <HStack hAlign="end">
          <Button type="submit" label="Ask" variant="primary" isDisabled={isWaiting} />
        </HStack>
      </VStack>
      <Text type="supporting" color="secondary">
        Questions go to OpenRouter and NVIDIA, which may keep them and learn from them. Leave
        out anything private. Answers can be wrong.
      </Text>
    </VStack>
  );
}

/** The answer as text, never as markup. Only records that the server found become links. */
function Answer({ answer }: { answer: AssistantAnswer }) {
  const records = answer.records ?? [];
  const parts = records.length
    ? answer.text.split(new RegExp(`\\b(${records.join("|")})\\b`))
    : [answer.text];
  return (
    <p className="written">
      {parts.map((part, index) =>
        records.includes(part) ? (
          <Link key={index} href={`/${part.startsWith("TC-") ? "cases" : "bugs"}/${part}`}>
            {part}
          </Link>
        ) : (
          part
        ),
      )}
    </p>
  );
}
