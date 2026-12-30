import { REPOSITORY } from "../repository";
import { folder, JOBS, type AchievementId, type Job } from "./profile";

/** Something that shows the skill at work: a page of this website, or code on GitHub. */
export interface Example {
  text: string;
  href: string;
}

export interface Skill {
  /** Its name in the address. */
  id: string;
  name: string;
  /** Tomer confirmed it, because the CV names such a skill at one job or at none. */
  isInEveryJob?: boolean;
  /** Only where the CV says so, or Tomer confirmed it. */
  usedFor: AchievementId[];
  /** Only what this project really uses. */
  examples: Example[];
}

export const SKILL_GROUPS: { name: string; skills: Skill[] }[] = [
  {
    name: "Test automation",
    skills: [
      {
        id: "playwright",
        name: "Playwright",
        usedFor: ["agentTools", "tests"],
        examples: [
          { text: "Browser tests of two shops and of this website", href: folder("tests/ui") },
          {
            text: "Our own classes around Playwright",
            href: folder("utilities/integrations/playwright_utils"),
          },
          { text: "Results of the latest test runs", href: "/runs" },
        ],
      },
      {
        id: "pytest",
        name: "pytest",
        usedFor: [],
        examples: [
          { text: "All tests, by kind", href: folder("tests") },
          { text: "One manager for each tested site", href: folder("tests/fixtures") },
        ],
      },
      { id: "selenium", name: "Selenium", usedFor: ["coverage"], examples: [] },
      { id: "puppeteer", name: "Puppeteer", usedFor: ["coverage"], examples: [] },
      {
        id: "infrastructure",
        name: "Test infrastructure",
        usedFor: ["framework", "coverage"],
        examples: [
          { text: "The shared checks and tools of every test", href: folder("utilities") },
          { text: "One class for each tested page", href: folder("src/pages") },
        ],
      },
      {
        id: "appium",
        name: "Appium and Android",
        usedFor: ["coverage"],
        examples: [],
      },
      {
        id: "allure",
        name: "Allure",
        usedFor: ["speed"],
        examples: [
          { text: "Play a launch and download its Allure report", href: "/launcher" },
          {
            text: "Reports that hide secrets",
            href: folder("utilities/integrations/allure_utils"),
          },
        ],
      },
    ],
  },
  {
    name: "AI",
    skills: [
      {
        id: "ai-agents",
        name: "AI agents",
        usedFor: ["agents", "agentTools", "firstAgents"],
        examples: [
          { text: "Agents that plan, write and review tests", href: folder(".claude/agents") },
          {
            text: "An MCP server that lets agents read test runs",
            href: folder("test_runner/mcp"),
          },
          { text: "A demo of an agent at work", href: "/integrations" },
        ],
      },
    ],
  },
  {
    name: "Performance and quality",
    skills: [
      {
        id: "locust",
        name: "Locust load tests",
        usedFor: ["load"],
        examples: [
          { text: "Load tests of a shop’s products", href: folder("tests/stress") },
          { text: "Play a load launch and download its report", href: "/launcher" },
        ],
      },
      {
        id: "axe-core",
        name: "Axe Core accessibility",
        usedFor: ["accessibility"],
        examples: [
          { text: "Accessibility tests", href: folder("tests/accessibility") },
          { text: "Play a launch and download an accessibility report", href: "/launcher" },
        ],
      },
    ],
  },
  {
    name: "Systems tested",
    skills: [
      {
        id: "api",
        name: "APIs",
        isInEveryJob: true,
        usedFor: ["tests"],
        examples: [
          { text: "API tests of a shop and of this website", href: folder("tests/api") },
          { text: "One class for each API resource", href: folder("src/backend") },
        ],
      },
      {
        id: "databases",
        name: "Databases",
        isInEveryJob: true,
        usedFor: ["tests"],
        examples: [
          {
            text: "How this website stores cases, bugs and runs",
            href: folder("test_runner/server/storage"),
          },
        ],
      },
      {
        id: "end-to-end",
        name: "End-to-end flows",
        isInEveryJob: true,
        usedFor: ["tests"],
        examples: [{ text: "From a new customer to the first invoice", href: folder("tests/e2e") }],
      },
      { id: "voice", name: "Voice and media", usedFor: ["voice"], examples: [] },
      {
        id: "blockchain",
        name: "Blockchain and Web3",
        usedFor: ["crossChain", "coverage"],
        examples: [],
      },
    ],
  },
  {
    name: "Programming",
    skills: [
      {
        id: "python",
        name: "Python",
        isInEveryJob: true,
        usedFor: ["load"],
        examples: [
          { text: "The tests, the tools and the server of this project", href: REPOSITORY },
        ],
      },
      {
        id: "typescript",
        name: "TypeScript",
        usedFor: [],
        examples: [{ text: "The website you are looking at", href: folder("test_runner/web/src") }],
      },
      {
        id: "oop",
        name: "OOP and design patterns",
        isInEveryJob: true,
        usedFor: [],
        examples: [
          { text: "Page objects, one class for each page", href: folder("src/pages") },
          { text: "The checks behind every test", href: folder("utilities/verifications") },
        ],
      },
    ],
  },
  {
    name: "Delivery and tools",
    skills: [
      { id: "gitlab", name: "GitLab CI/CD", usedFor: ["speed"], examples: [] },
      {
        id: "github",
        name: "GitHub",
        usedFor: [],
        examples: [
          { text: "The public repository", href: REPOSITORY },
          { text: "Its pipelines", href: folder(".github/workflows") },
        ],
      },
      {
        id: "tracking",
        name: "Jira, ReportPortal and Gerrit",
        usedFor: ["agentTools"],
        examples: [],
      },
      { id: "alerts", name: "Slack and Google APIs", usedFor: ["speed"], examples: [] },
    ],
  },
];

/** In the CV, but without a job or an example here, so they are only named. */
export const OTHER_SKILLS =
  "JavaScript, functional programming, Applitools, Tuskr, Postman, Bitbucket, Confluence, Linear, Argo CD and Azure.";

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
