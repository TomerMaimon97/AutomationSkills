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
import { useLanguage } from "../language/Language";
import type { Texts } from "../language/en";
import { Filled } from "./Filled";

interface Provider {
  icon: LucideIcon;
  id: keyof Texts["integrations"]["providers"]["texts"];
  name: string;
  /** This website really uses it. */
  isUsed: boolean;
  api: string;
  href: string;
}

const PROVIDERS: Provider[] = [
  {
    icon: Route,
    id: "openRouter",
    name: "OpenRouter",
    isUsed: true,
    api: "OpenRouter API",
    href: "https://openrouter.ai/docs/quickstart",
  },
  {
    icon: Cpu,
    id: "nvidia",
    name: "NVIDIA",
    isUsed: true,
    api: "NVIDIA NIM API",
    href: "https://docs.api.nvidia.com/nim/reference/llm-apis",
  },
  {
    icon: MessageCircle,
    id: "openAi",
    name: "OpenAI",
    isUsed: false,
    api: "OpenAI API",
    href: "https://developers.openai.com/api/docs",
  },
  {
    icon: Bot,
    id: "claude",
    name: "Anthropic Claude",
    isUsed: false,
    api: "Claude API",
    href: "https://platform.claude.com/docs/en/home",
  },
  {
    icon: Film,
    id: "gemini",
    name: "Google Gemini",
    isUsed: false,
    api: "Gemini API",
    href: "https://ai.google.dev/gemini-api/docs",
  },
  {
    icon: AudioLines,
    id: "mistral",
    name: "Mistral",
    isUsed: false,
    api: "Mistral API",
    href: "https://docs.mistral.ai/api",
  },
  {
    icon: Laptop,
    id: "ollama",
    name: "Ollama",
    isUsed: false,
    api: "Ollama API",
    href: "https://docs.ollama.com/api/introduction",
  },
];

type Job = keyof Texts["integrations"]["providers"]["jobs"];

/** AI models that read results through an API. This page asks none of them. */
export function AiProviders() {
  const { onSite } = useSite();
  const { integrations, common } = useLanguage().texts;
  const { providers } = integrations;
  const [id, setId] = useState<Job>("report");
  const job = providers.jobs[id];
  return (
    <section id="providers" className="story-section" tabIndex={-1}>
      <VStack gap={6}>
        <VStack gap={1}>
          <Heading level={2}>{providers.title}</Heading>
          <Text as="p" color="secondary" className="intro">
            <Filled
              text={providers.intro}
              parts={{ run: <Link href={onSite("/runs")}>{providers.introRun}</Link> }}
            />
          </Text>
        </VStack>
        <div className="choice wide-choice">
          <SegmentedControl label={providers.job} value={id} onChange={(value) => setId(value as Job)}>
            {Object.entries(providers.jobs).map(([value, { name }]) => (
              <SegmentedControlItem key={value} value={value} label={name} />
            ))}
          </SegmentedControl>
        </div>
        <div className="ai-job" aria-live="polite">
          <VStack gap={2}>
            <Heading level={3}>{providers.gets}</Heading>
            <ul>
              {[job.results, job.details, job.context].map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </VStack>
          <VStack gap={2}>
            <Heading level={3}>{providers.answers}</Heading>
            <Text as="p">{job.answer}</Text>
          </VStack>
        </div>
        <Text as="p" color="secondary" className="intro">
          {providers.note}
        </Text>
        <ul className="results">
          {PROVIDERS.map(({ icon, id: provider, name, isUsed, api, href }) => (
            <li key={name} className="integration ai-provider">
              <span className="how-icon">
                <Icon icon={icon} />
              </span>
              <VStack gap={0}>
                <Text weight="medium">{name}</Text>
                <Text color="secondary">{providers.texts[provider]}</Text>
              </VStack>
              <span>
                <Token
                  size="sm"
                  color={isUsed ? "green" : "default"}
                  label={isUsed ? common.usedHere : common.example}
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
