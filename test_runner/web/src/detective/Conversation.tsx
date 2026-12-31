import { Button } from "@astryxdesign/core/Button";
import { HStack } from "@astryxdesign/core/HStack";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { TextArea } from "@astryxdesign/core/TextArea";
import { VStack } from "@astryxdesign/core/VStack";
import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent, type ReactNode } from "react";

import { Problem } from "../components/Problem";
import { useLanguage } from "../language/Language";
import { Answer } from "./Answer";
import type { Reply } from "./bot";

const LONGEST_QUESTION = 500;

type Answering = (signal: AbortSignal) => Promise<Reply>;

export interface ReadyQuestion {
  label: string;
  answer: Answering;
}

interface Exchange {
  question: string;
  answer: Answering;
  reply?: Reply;
  error?: Error;
}

interface ConversationProps {
  greeting: string;
  ready: ReadyQuestion[];
  /** Answers what the visitor typed. */
  onQuestion: (text: string, signal: AbortSignal) => Promise<Reply>;
  /** Shown until the answer is there. */
  waiting: ReactNode;
  /** Shown under an answer, such as an offer to ask someone else. */
  after?: (reply: Reply, question: string) => ReactNode;
  note?: string;
  text: string;
  onText: (text: string) => void;
  onWaiting: (isWaiting: boolean) => void;
}

/** Questions and answers under each other, for the bot and for the AI. */
export function Conversation(props: ConversationProps) {
  const { greeting, ready, onQuestion, waiting, after, note, text, onText, onWaiting } = props;
  const { texts } = useLanguage();
  const { chat } = texts.detective;
  const [exchanges, setExchanges] = useState<Exchange[]>([]);
  const request = useRef<AbortController | null>(null);
  const talk = useRef<HTMLDivElement>(null);
  useEffect(() => () => request.current?.abort(), []);
  useEffect(() => {
    talk.current?.scrollTo({ top: talk.current.scrollHeight });
  }, [exchanges]);

  const last = exchanges.at(-1);
  const isWaiting = last !== undefined && !last.reply && !last.error;
  useEffect(() => onWaiting(isWaiting), [isWaiting, onWaiting]);

  const ask = (earlier: Exchange[], question: string, answer: Answering) => {
    const current = new AbortController();
    request.current = current;
    const finish = (end: Pick<Exchange, "reply" | "error">) => {
      if (!current.signal.aborted) setExchanges([...earlier, { question, answer, ...end }]);
    };
    setExchanges([...earlier, { question, answer }]);
    answer(current.signal).then(
      (reply) => finish({ reply }),
      (error: Error) => finish({ error }),
    );
  };
  const submit = () => {
    const typed = text.trim();
    if (!typed || isWaiting) return;
    onText("");
    ask(exchanges, typed, (signal) => onQuestion(typed, signal));
  };
  const onKey = (event: KeyboardEvent) => {
    // Shift and Enter makes a new line. Enter also ends a word in some languages.
    if (event.key !== "Enter" || event.shiftKey || event.nativeEvent.isComposing) return;
    event.preventDefault();
    submit();
  };

  return (
    <VStack gap={4}>
      <div className="talk" ref={talk} role="log" aria-label={chat.conversation} tabIndex={0}>
        <Text as="p">{greeting}</Text>
        {exchanges.map(({ question, answer, reply, error }, index) => (
          <VStack gap={3} key={index}>
            <p className="said" dir="auto">{question}</p>
            {reply && <Answer text={reply.text} records={reply.records} />}
            {reply?.link && <Link href={reply.link.href}>{reply.link.label}</Link>}
            {reply && after?.(reply, question)}
            {!reply && !error && waiting}
            {error && (
              <Problem
                title={chat.noAnswer}
                error={error}
                {...(index === exchanges.length - 1 && {
                  action: {
                    label: texts.actions.tryAgain,
                    onClick: () => ask(exchanges.slice(0, -1), question, answer),
                  },
                })}
              />
            )}
          </VStack>
        ))}
      </div>
      {ready.length > 0 && (
        <HStack gap={2} wrap="wrap">
          {ready.map(({ label, answer }) => (
            <Button
              key={label}
              size="sm"
              label={label}
              isDisabled={isWaiting}
              onClick={() => ask(exchanges, label, answer)}
            />
          ))}
        </HStack>
      )}
      <VStack
        as="form"
        gap={2}
        onSubmit={(event: FormEvent) => {
          event.preventDefault();
          submit();
        }}
      >
        <TextArea
          label={chat.question}
          rows={2}
          maxLength={LONGEST_QUESTION}
          value={text}
          onChange={onText}
          onKeyDown={onKey}
        />
        <HStack hAlign="end">
          <Button type="submit" label={chat.send} variant="primary" isDisabled={isWaiting} />
        </HStack>
      </VStack>
      {note && (
        <Text type="supporting" color="secondary">
          {note}
        </Text>
      )}
    </VStack>
  );
}
