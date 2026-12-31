import type { Texts } from "../language/en";
import { REPOSITORY } from "../repository";

export const EMAIL = "Tomermai123@gmail.com";
export const LINKEDIN = "https://www.linkedin.com/in/tomer-maimon-b6302b204";
export const GITHUB = "https://github.com/TomerMaimon97";

export type AchievementId = keyof Texts["about"]["achievements"];

type JobTexts = Texts["about"]["jobs"];

export interface Job {
  id: keyof JobTexts;
  company: string;
  /** The square mark that the company itself publishes. */
  logo: string;
  years: string;
  achievements: AchievementId[];
}

/** Newest first. */
export const JOBS: Job[] = [
  {
    id: "audiocodes",
    company: "AudioCodes",
    logo: "/logos/audiocodes.png",
    years: "2026 – 2027",
    achievements: ["agents", "agentTools", "voice"],
  },
  {
    id: "dcentralab",
    company: "DcentraLab",
    logo: "/logos/dcentralab.png",
    years: "2024 – 2026",
    achievements: [
      "speed",
      "crossChain",
      "firstAgents",
      "accessibility",
      "load",
      "coverage",
      "mentoring",
    ],
  },
  {
    id: "adom",
    company: "Adom Technology",
    logo: "/logos/adom.png",
    years: "2023 – 2024",
    achievements: ["framework", "tests", "shops"],
  },
];

/** The address of a folder of the repository. */
export function folder(path: string): string {
  return `${REPOSITORY}/tree/main/${path}`;
}
