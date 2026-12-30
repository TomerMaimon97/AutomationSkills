import { Button } from "@astryxdesign/core/Button";
import { HStack } from "@astryxdesign/core/HStack";
import { SegmentedControl, SegmentedControlItem } from "@astryxdesign/core/SegmentedControl";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { useState } from "react";

import type { AssistantAnswer, AssistantQuestion } from "../api/client";
import { useSession } from "../api/session";
import { useSite } from "../api/site";
import { readyQuestions, subject, type Failure } from "./aiQuestions";
import { Bot, type Reply } from "./bot";
import { Conversation } from "./Conversation";
import type { Guide } from "./guide";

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
  const [mode, setMode] = useState<Mode>(failure ? "ai" : "bot");
  // Shared, so that a question can move from the bot to the AI.
  const [text, setText] = useState("");

  const bot = new Bot(api, guide, site);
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
          label="Who answers"
          size="sm"
          layout="fill"
          value={mode}
          onChange={(value) => setMode(value as Mode)}
        >
          <SegmentedControlItem value="bot" label="Bot" />
          <SegmentedControlItem value="ai" label="AI" />
        </SegmentedControl>
      )}
      {/* Both stay, so that changing sides loses no answer. */}
      <div hidden={mode !== "bot"}>
        <Conversation
          greeting="Hoot! Ask me about this page, or about the cases, bugs and runs."
          ready={guide.questions.map((label) => ({
            label,
            answer: (signal) => bot.answer(label, signal),
          }))}
          onQuestion={(typed, signal) => bot.answer(typed, signal)}
          waiting="Looking through my files."
          after={(reply, question) =>
            reply.isLost &&
            hasAssistant && (
              <HStack>
                <Button size="sm" label="Ask the AI instead" onClick={() => moveToAi(question)} />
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
              greeting="The AI reads the results and explains them. It does not remember earlier questions."
              ready={readyQuestions(about, site).map(({ label, question }) => ({
                label,
                answer: (signal) => askAi(question, signal),
              }))}
              onQuestion={(typed, signal) =>
                askAi({ ...about, topic: "question", text: typed }, signal)
              }
              waiting="Reading the results. This can take half a minute."
              note="Questions go to OpenRouter and NVIDIA, which may keep them and learn from them. Leave out anything private. Answers can be wrong."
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
