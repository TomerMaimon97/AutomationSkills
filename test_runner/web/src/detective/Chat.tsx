import { Button } from "@astryxdesign/core/Button";
import { HStack } from "@astryxdesign/core/HStack";
import { SegmentedControl, SegmentedControlItem } from "@astryxdesign/core/SegmentedControl";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { useState } from "react";

import type { AssistantAnswer, AssistantQuestion } from "../api/client";
import { useSession } from "../api/session";
import { useSite } from "../api/site";
import { useLanguage } from "../language/Language";
import { readyQuestions, subject, type Failure } from "./aiQuestions";
import { Bot, type Reply } from "./bot";
import { Conversation } from "./Conversation";
import type { Guide } from "./guide";
import { Thinking } from "./Thinking";

type Mode = "bot" | "ai";

interface ChatProps {
  guide: Guide;
  pathname: string;
  failure: Failure | null;
  onWaiting: (isWaiting: boolean) => void;
}

/** The bot is free and answers at once. The AI is chosen on purpose, as it sends text away. */
export function Chat({ guide, pathname, failure, onWaiting }: ChatProps) {
  const { api, hasAssistant } = useSession();
  const { site } = useSite();
  const language = useLanguage();
  const { chat } = language.texts.detective;
  const [mode, setMode] = useState<Mode>(failure ? "ai" : "bot");
  // Shared, so that a question can move from the bot to the AI.
  const [text, setText] = useState("");

  const bot = new Bot(api, guide, site, language);
  const about = subject(pathname, failure);
  const askAi = async (question: AssistantQuestion, signal: AbortSignal): Promise<Reply> => {
    const answer = await api.post<AssistantAnswer>("/api/assistant", question, signal);
    return { text: answer.text, records: answer.records ?? [] };
  };
  const moveToAi = (question: string) => {
    setText(question);
    setMode("ai");
  };

  return (
    <VStack gap={4}>
      {hasAssistant && (
        <SegmentedControl
          label={chat.whoAnswers}
          size="sm"
          layout="fill"
          value={mode}
          onChange={(value) => setMode(value as Mode)}
        >
          <SegmentedControlItem value="bot" label={chat.bot} />
          <SegmentedControlItem value="ai" label={chat.ai} />
        </SegmentedControl>
      )}
      {/* Both stay, so that changing sides loses no answer. */}
      <div hidden={mode !== "bot"}>
        <Conversation
          greeting={chat.greeting}
          ready={guide.questions.map((label) => ({
            label,
            answer: (signal) => bot.answer(label, signal),
          }))}
          onQuestion={(typed, signal) => bot.answer(typed, signal)}
          waiting={<Text color="secondary">{chat.waiting}</Text>}
          after={(reply, question) =>
            reply.isLost &&
            hasAssistant && (
              <HStack>
                <Button size="sm" label={chat.askAi} onClick={() => moveToAi(question)} />
              </HStack>
            )
          }
          text={text}
          onText={setText}
          onWaiting={onWaiting}
        />
      </div>
      {hasAssistant && (
        <div hidden={mode !== "ai"}>
          <VStack gap={4}>
            {failure && <Text weight="medium">{failure.title}</Text>}
            <Conversation
              greeting={chat.aiGreeting}
              ready={readyQuestions(about, site, language).map(({ label, question }) => ({
                label,
                answer: (signal) => askAi(question, signal),
              }))}
              onQuestion={(typed, signal) =>
                askAi({ ...about, topic: "question", text: typed }, signal)
              }
              waiting={<Thinking />}
              note={chat.aiNote}
              text={text}
              onText={setText}
              onWaiting={onWaiting}
            />
          </VStack>
        </div>
      )}
    </VStack>
  );
}
