import { Heading } from "@astryxdesign/core/Heading";
import { Icon } from "@astryxdesign/core/Icon";
import { Link } from "@astryxdesign/core/Link";
import { SegmentedControl, SegmentedControlItem } from "@astryxdesign/core/SegmentedControl";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { VStack } from "@astryxdesign/core/VStack";
import {
  AudioLines,
  Bot,
  Cpu,
  Film,
  Laptop,
  MessageCircle,
  Route,
  type LucideIcon,
} from "lucide-react";
import { useState } from "react";

import { useSite } from "../api/site";

interface Provider {
  icon: LucideIcon;
  name: string;
  text: string;
  /** This website really uses it. */
  isUsed: boolean;
  api: string;
  href: string;
}

const PROVIDERS: Provider[] = [
  {
    icon: Route,
    name: "OpenRouter",
    text: "Reaches the models of many providers with one key. The detective on this website asks through it.",
    isUsed: true,
    api: "OpenRouter API",
    href: "https://openrouter.ai/docs/quickstart",
  },
  {
    icon: Cpu,
    name: "NVIDIA",
    text: "Its free Nemotron models write the detective’s answers, through OpenRouter. It also has an API of its own.",
    isUsed: true,
    api: "NVIDIA NIM API",
    href: "https://docs.api.nvidia.com/nim/reference/llm-apis",
  },
  {
    icon: MessageCircle,
    name: "OpenAI",
    text: "The GPT models can read the log of a failure together with its screenshot.",
    isUsed: false,
    api: "OpenAI API",
    href: "https://developers.openai.com/api/docs",
  },
  {
    icon: Bot,
    name: "Anthropic Claude",
    text: "The Claude models can read a long log beside the code of the test, to find the line at fault.",
    isUsed: false,
    api: "Claude API",
    href: "https://platform.claude.com/docs/en/home",
  },
  {
    icon: Film,
    name: "Google Gemini",
    text: "The Gemini models can also watch the video of a failed browser test.",
    isUsed: false,
    api: "Gemini API",
    href: "https://ai.google.dev/gemini-api/docs",
  },
  {
    icon: AudioLines,
    name: "Mistral",
    text: "A European provider. A company can also run its open models on its own servers.",
    isUsed: false,
    api: "Mistral API",
    href: "https://docs.mistral.ai/api",
  },
  {
    icon: Laptop,
    name: "Ollama",
    text: "Runs open models on your own computer, so that logs and reports never have to leave it.",
    isUsed: false,
    api: "Ollama API",
    href: "https://docs.ollama.com/api/introduction",
  },
];

interface Job {
  id: string;
  name: string;
  sent: string[];
  answer: string;
}

const JOBS: Job[] = [
  {
    id: "report",
    name: "Analyse a report",
    sent: [
      "The results of the Allure report, as text",
      "The tests that did not pass, with their messages",
      "The bugs that are already recorded",
    ],
    answer:
      "Three of 84 tests failed, all at the checkout. Two are a known bug. The third is new, so start there: the total ignores the discount.",
  },
  {
    id: "runs",
    name: "Compare test runs",
    sent: [
      "The counts of this run and of the one before",
      "What newly fails, still fails and is fixed, compared by code",
      "The environment and the commit of both runs",
    ],
    answer:
      "Login is fixed. One checkout test fails for the first time, and only on staging. It passed on the commit before, so the last change is the likely cause.",
  },
  {
    id: "issue",
    name: "Locate the issue",
    sent: [
      "The step that failed, with its message and log",
      "The test case, and how the test ended before",
      "The code that changed since it last passed",
    ],
    answer:
      "The page shows what the API returns, so the fault is in the API. The change to the cart rounds the price before the discount. Check that line first.",
  },
];

/** AI models that read results through an API. This page asks none of them. */
export function AiProviders() {
  const { onSite } = useSite();
  const [id, setId] = useState("report");
  const job = JOBS.find((one) => one.id === id);
  return (
    <section id="providers" className="story-section" tabIndex={-1}>
      <VStack gap={6}>
        <VStack gap={1}>
          <Heading level={2}>AI that reads the results</Heading>
          <Text as="p" color="secondary" className="intro">
            Through its API, an AI model can analyse a report, compare test runs and help to locate an
            issue. The answers here are made up. For a real one, open a{" "}
            <Link href={onSite("/runs")}>test run</Link> and ask the detective.
          </Text>
        </VStack>
        <div className="choice wide-choice">
          <SegmentedControl label="Job for the AI" value={id} onChange={setId}>
            {JOBS.map(({ id: value, name }) => (
              <SegmentedControlItem key={value} value={value} label={name} />
            ))}
          </SegmentedControl>
        </div>
        {job && (
          <div className="ai-job" aria-live="polite">
            <VStack gap={2}>
              <Heading level={3}>What it gets</Heading>
              <ul>
                {job.sent.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </VStack>
            <VStack gap={2}>
              <Heading level={3}>What it answers</Heading>
              <Text as="p">{job.answer}</Text>
            </VStack>
          </div>
        )}
        <Text as="p" color="secondary" className="intro">
          An AI can be wrong, so a person checks the answer before a bug is opened. Passwords, tokens
          and personal data are left out of what is sent.
        </Text>
        <ul className="results">
          {PROVIDERS.map(({ icon, name, text, isUsed, api, href }) => (
            <li key={name} className="integration ai-provider">
              <span className="how-icon">
                <Icon icon={icon} />
              </span>
              <VStack gap={0}>
                <Text weight="medium">{name}</Text>
                <Text color="secondary">{text}</Text>
              </VStack>
              <span>
                <Token
                  size="sm"
                  color={isUsed ? "green" : "default"}
                  label={isUsed ? "Used here" : "Example"}
                />
              </span>
              <Link href={href} isExternalLink>
                {api}
              </Link>
            </li>
          ))}
        </ul>
      </VStack>
    </section>
  );
}
