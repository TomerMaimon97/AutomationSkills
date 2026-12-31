import type { Texts } from "../language/en";
import { REPOSITORY } from "../repository";
import { folder, JOBS, type AchievementId, type Job } from "./profile";

/** Something that shows the skill at work: a page of this website, or code on GitHub. */
export interface Example {
  text: keyof Texts["about"]["examples"];
  href: string;
}

export interface Skill {
  /** Its name in the address. */
  id: keyof Texts["about"]["skills"];
  /** Tomer confirmed it, because the CV names such a skill at one job or at none. */
  isInEveryJob?: boolean;
  /** Only where the CV says so, or Tomer confirmed it. */
  usedFor: AchievementId[];
  /** Only what this project really uses. */
  examples: Example[];
}

export const SKILL_GROUPS: { id: keyof Texts["about"]["skillGroups"]; skills: Skill[] }[] = [
  {
    id: "automation",
    skills: [
      {
        id: "playwright",
        usedFor: ["agentTools", "tests"],
        examples: [
          { text: "browserTests", href: folder("tests/ui") },
          {
            text: "playwrightClasses",
            href: folder("utilities/integrations/playwright_utils"),
          },
          { text: "latestRuns", href: "/runs" },
        ],
      },
      {
        id: "pytest",
        usedFor: [],
        examples: [
          { text: "allTests", href: folder("tests") },
          { text: "managers", href: folder("tests/fixtures") },
        ],
      },
      { id: "selenium", usedFor: ["coverage"], examples: [] },
      { id: "puppeteer", usedFor: ["coverage"], examples: [] },
      {
        id: "infrastructure",
        usedFor: ["framework", "coverage"],
        examples: [
          { text: "sharedChecks", href: folder("utilities") },
          { text: "pageClasses", href: folder("src/pages") },
        ],
      },
      {
        id: "appium",
        usedFor: ["coverage"],
        examples: [],
      },
      {
        id: "allure",
        usedFor: ["speed"],
        examples: [
          { text: "launchAllure", href: "/launcher" },
          {
            text: "safeReports",
            href: folder("utilities/integrations/allure_utils"),
          },
        ],
      },
    ],
  },
  {
    id: "ai",
    skills: [
      {
        id: "ai-agents",
        usedFor: ["agents", "agentTools", "firstAgents"],
        examples: [
          { text: "agents", href: folder(".claude/agents") },
          {
            text: "mcpServer",
            href: folder("test_runner/mcp"),
          },
          { text: "agentDemo", href: "/integrations" },
        ],
      },
    ],
  },
  {
    id: "quality",
    skills: [
      {
        id: "locust",
        usedFor: ["load"],
        examples: [
          { text: "loadTests", href: folder("tests/stress") },
          { text: "launchLoad", href: "/launcher" },
        ],
      },
      {
        id: "axe-core",
        usedFor: ["accessibility"],
        examples: [
          { text: "accessibilityTests", href: folder("tests/accessibility") },
          { text: "launchAccessibility", href: "/launcher" },
        ],
      },
    ],
  },
  {
    id: "systems",
    skills: [
      {
        id: "api",
        isInEveryJob: true,
        usedFor: ["tests"],
        examples: [
          { text: "apiTests", href: folder("tests/api") },
          { text: "apiClasses", href: folder("src/backend") },
        ],
      },
      {
        id: "databases",
        isInEveryJob: true,
        usedFor: ["tests"],
        examples: [
          {
            text: "storage",
            href: folder("test_runner/server/storage"),
          },
        ],
      },
      {
        id: "end-to-end",
        isInEveryJob: true,
        usedFor: ["tests"],
        examples: [{ text: "journey", href: folder("tests/e2e") }],
      },
      { id: "voice", usedFor: ["voice"], examples: [] },
      {
        id: "blockchain",
        usedFor: ["crossChain", "coverage"],
        examples: [],
      },
    ],
  },
  {
    id: "programming",
    skills: [
      {
        id: "python",
        isInEveryJob: true,
        usedFor: ["load"],
        examples: [
          { text: "project", href: REPOSITORY },
        ],
      },
      {
        id: "typescript",
        usedFor: [],
        examples: [{ text: "website", href: folder("test_runner/web/src") }],
      },
      {
        id: "oop",
        isInEveryJob: true,
        usedFor: [],
        examples: [
          { text: "pageObjects", href: folder("src/pages") },
          { text: "checks", href: folder("utilities/verifications") },
        ],
      },
    ],
  },
  {
    id: "delivery",
    skills: [
      { id: "gitlab", usedFor: ["speed"], examples: [] },
      {
        id: "github",
        usedFor: [],
        examples: [
          { text: "repository", href: REPOSITORY },
          { text: "pipelines", href: folder(".github/workflows") },
        ],
      },
      {
        id: "tracking",
        usedFor: ["agentTools"],
        examples: [],
      },
      { id: "alerts", usedFor: ["speed"], examples: [] },
    ],
  },
];

const SKILLS = SKILL_GROUPS.flatMap(({ skills }) => skills);
const [FIRST] = SKILLS;

/** The skill with this name in the address, or the first one for an unknown name. */
export function skillNamed(id: string | null): Skill {
  const skill = SKILLS.find((known) => known.id === id) ?? FIRST;
  if (!skill) throw new Error("There are no skills");
  return skill;
}

/** The jobs that used a skill, each with the achievements that needed it. */
export function jobsWith({ usedFor, isInEveryJob }: Skill): Job[] {
  return JOBS.map((job) => ({
    ...job,
    achievements: job.achievements.filter((achievement) => usedFor.includes(achievement)),
  })).filter(({ achievements }) => isInEveryJob || achievements.length > 0);
}
