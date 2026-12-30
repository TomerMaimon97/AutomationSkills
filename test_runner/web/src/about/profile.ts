import { REPOSITORY } from "../repository";

export const EMAIL = "Tomermai123@gmail.com";
export const LINKEDIN = "https://www.linkedin.com/in/tomer-maimon-b6302b204";
export const GITHUB = "https://github.com/TomerMaimon97";
/** The CV without the phone number, which must never be on this public site. */
export const CV = "/tomer-maimon-cv.pdf";

/** A number and what it counts. */
export interface Figure {
  name: string;
  value: string;
  note?: string;
}

/** True of the whole career. What belongs to one job is in its `results`, never here. */
export const FIGURES: Figure[] = [
  { name: "Automated tests written", value: "1,000+", note: "Over all jobs" },
  { name: "In test automation", value: "Since 2023", note: "From first framework to AI agents" },
  { name: "Companies", value: "3", note: "From 10 to over 1000 employees" },
  { name: "Kinds of systems tested", value: "4", note: "Web, mobile, voice and blockchain" },
];

/** What was done in the jobs. Each is in the CV, and a skill names those that needed it. */
const ACHIEVEMENTS = {
  agents:
    "Built AI agents that know the repository, and speed up bug investigation and the writing of automated tests.",
  agentTools:
    "Connected the agents to Jira, ReportPortal, Gerrit and Playwright, and gave them the repository and the requirements as context. They investigate better and use up to 95% fewer tokens.",
  voice:
    "Developed automation and investigation workflows for enterprise voice and AI systems: SIP call flows, SBCs, STT and TTS providers, and audio debugging.",
  speed:
    "Cut the time of test runs by 70%, locally and in GitLab CI/CD, and built automatic reports and alerts with Allure, Slack and Google APIs.",
  crossChain:
    "Found bugs in cross-chain algorithms, in test and in production, that put live tokens at risk.",
  firstAgents: "Led the company’s first use of AI agents for writing tests and investigating bugs.",
  accessibility:
    "Led accessibility for the whole company with Axe Core, and coordinated the fixes of all development teams.",
  load: "Led load and stress tests of HTTP and WebSocket with Python Locust.",
  coverage:
    "Built test infrastructure and coverage for frontend, backend and blockchains, and Android tests with Appium on emulators and real devices.",
  mentoring: "Mentored junior automation developers and reviewed their code.",
  framework: "Designed, built and led an automation framework for the whole company, from scratch.",
  tests:
    "Wrote over 250 automated UI, API, database and end-to-end tests, which save over 100 hours of manual testing in every cycle.",
  shops: "Worked alone and in Agile teams on large e-commerce and back-office systems.",
} as const;

export type AchievementId = keyof typeof ACHIEVEMENTS;

export interface Job {
  company: string;
  /** The square mark that the company itself publishes. */
  logo: string;
  field: string;
  size: string;
  role: string;
  years: string;
  results: Figure[];
  achievements: AchievementId[];
}

/** Newest first. */
export const JOBS: Job[] = [
  {
    company: "AudioCodes",
    logo: "/logos/audiocodes.png",
    field: "Audio and media, on Nasdaq",
    size: "1000+ employees",
    role: "QA & Automation Engineer",
    years: "2026 – 2027",
    results: [{ name: "Fewer AI tokens used", value: "Up to 95%" }],
    achievements: ["agents", "agentTools", "voice"],
  },
  {
    company: "DcentraLab",
    logo: "/logos/dcentralab.png",
    field: "Blockchains and Web3",
    size: "30–60 employees",
    role: "Automation Engineer",
    years: "2024 – 2026",
    results: [{ name: "Less time for a test run", value: "70%" }],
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
    company: "Adom Technology",
    logo: "/logos/adom.png",
    field: "Software solutions",
    size: "10–20 employees",
    role: "QA Automation Engineer",
    years: "2023 – 2024",
    results: [
      { name: "Automated tests written here", value: "250+" },
      { name: "Manual testing saved per cycle", value: "100+ hours" },
    ],
    achievements: ["framework", "tests", "shops"],
  },
];

export function textOf(achievement: AchievementId): string {
  return ACHIEVEMENTS[achievement];
}

export const BACKGROUND = [
  {
    title: "Education",
    lines: [
      "QA automation and software testing, ISTQB certified (2023)",
      "Mechanical engineering studies, Ben-Gurion University and Sapir Academic College (2022)",
    ],
  },
  {
    title: "Military service",
    lines: [
      "Captain in the reserves, IDF: combat search and rescue officer, and operations officer of an infantry brigade",
      "Cadet in the pilots course of the Israeli Air Force, with 15 flight hours",
    ],
  },
  {
    title: "Leadership and volunteering",
    lines: [
      "Co-founder of WP Startup: hardware for the safety of workers, and software with AI",
      "Private tutor in mathematics and for the psychometric exam",
      "Volunteer at the Pisgat Amir special education school: two years of tutoring and planning activities",
    ],
  },
  { title: "Languages", lines: ["Hebrew", "English, at academic level (C2)"] },
];

/** The address of a folder of the repository. */
export function folder(path: string): string {
  return `${REPOSITORY}/tree/main/${path}`;
}
