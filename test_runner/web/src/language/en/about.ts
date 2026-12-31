import { counted } from "./common";

export const about = {
  cv: "/tomer-maimon-cv.pdf",
  downloadCv: "Download CV",
  sections: {
    profile: "Profile",
    skills: "Skills",
    experience: "Experience",
    background: "Background",
  },
  name: "Tomer Maimon",
  title: "QA, test automation and infrastructure engineer",
  intro:
    "I work in QA and test automation. I build test frameworks from the ground up, make existing ones faster and more reliable, and bring AI agents into the daily work of QA, for web, mobile, voice and blockchain systems.",
  email: "Email",
  figures: {
    tests: { name: "Automated tests written", value: "1,000+", note: "Over all jobs" },
    since: {
      name: "In QA and test automation",
      value: "Since 2023",
      note: "From first framework to AI agents",
    },
    companies: { name: "Companies", value: "3", note: "From 10 to over 1000 employees" },
    systems: {
      name: "Kinds of systems tested",
      value: "4",
      note: "Web, mobile, voice and blockchain",
    },
  },
  achievements: {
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
  },
  jobs: {
    audiocodes: {
      field: "Audio and media, on Nasdaq",
      size: "1000+ employees",
      role: "QA & Automation Engineer",
      results: { tokens: { name: "Fewer AI tokens used", value: "Up to 95%" } },
    },
    dcentralab: {
      field: "Blockchains and Web3",
      size: "30–60 employees",
      role: "Automation Engineer",
      results: { speed: { name: "Less time for a test run", value: "70%" } },
    },
    adom: {
      field: "Software solutions",
      size: "10–20 employees",
      role: "QA Automation Engineer",
      results: {
        tests: { name: "Automated tests written here", value: "250+" },
        hours: { name: "Manual testing saved per cycle", value: "100+ hours" },
      },
    },
  },
  background: {
    education: {
      title: "Education",
      first: "QA automation and software testing, ISTQB certified (2023)",
      second:
        "Mechanical engineering studies, Ben-Gurion University and Sapir Academic College (2022)",
      third: "",
    },
    military: {
      title: "Military service",
      first:
        "Captain in the reserves, IDF: combat search and rescue officer, and operations officer of an infantry brigade",
      second: "Cadet in the pilots course of the Israeli Air Force, with 15 flight hours",
      third: "",
    },
    leadership: {
      title: "Leadership and volunteering",
      first:
        "Co-founder of WP Startup: hardware for the safety of workers, and software with AI",
      second: "Private tutor in mathematics and for the psychometric exam",
      third:
        "Volunteer at the Pisgat Amir special education school: two years of tutoring and planning activities",
    },
    languages: {
      title: "Languages",
      first: "Hebrew",
      second: "English, at academic level (C2)",
      third: "",
    },
  },
  explorer: {
    title: "Skills, and where to see them",
    intro: "Choose a skill to see where I used it, and how it works in this project.",
    alsoWorksWith: "Also works with",
    others:
      "JavaScript, functional programming, Applitools, Tuskr, Postman, Bitbucket, Confluence, Linear, Argo CD and Azure.",
    seeIt: "See it in this project",
    inAllJobs: "Used in all three jobs",
    fromWork: "Examples from work",
    used: (skill: string) => `Used ${skill}`,
    /** For screen readers, when another skill is chosen. */
    summary: (skill: string, isInEveryJob: boolean, jobs: string[], examples: number) => {
      const used = isInEveryJob
        ? "used in all jobs"
        : jobs.length > 0
          ? `for example at ${jobs.join(" and ")}`
          : "used in this project";
      return `${skill}: ${used}${examples > 0 ? `, with ${counted(examples, "example")} here` : ""}.`;
    },
  },
  skillGroups: {
    automation: "Test automation",
    ai: "AI",
    quality: "Performance and quality",
    systems: "Systems tested",
    programming: "Programming",
    delivery: "Delivery and tools",
  },
  skills: {
    playwright: "Playwright",
    pytest: "pytest",
    selenium: "Selenium",
    puppeteer: "Puppeteer",
    infrastructure: "Test infrastructure",
    appium: "Appium and Android",
    allure: "Allure",
    "ai-agents": "AI agents",
    locust: "Locust load tests",
    "axe-core": "Axe Core accessibility",
    api: "APIs",
    databases: "Databases",
    "end-to-end": "End-to-end flows",
    voice: "Voice and media",
    blockchain: "Blockchain and Web3",
    python: "Python",
    typescript: "TypeScript",
    oop: "OOP and design patterns",
    gitlab: "GitLab CI/CD",
    github: "GitHub",
    tracking: "Jira, ReportPortal and Gerrit",
    alerts: "Slack and Google APIs",
  },
  examples: {
    browserTests: "Browser tests of two shops and of this website",
    playwrightClasses: "My own classes around Playwright",
    latestRuns: "Results of the latest test runs",
    allTests: "All tests, by kind",
    managers: "One manager for each tested site",
    sharedChecks: "The shared checks and tools of every test",
    pageClasses: "One class for each tested page",
    launchAllure: "Play a launch and download its Allure report",
    safeReports: "Reports that hide secrets",
    agents: "Agents that plan, write and review tests",
    mcpServer: "An MCP server that lets agents read test runs",
    agentDemo: "A demo of an agent at work",
    loadTests: "Load tests of a shop’s products",
    launchLoad: "Play a load launch and download its report",
    accessibilityTests: "Accessibility tests",
    launchAccessibility: "Play a launch and download an accessibility report",
    apiTests: "API tests of a shop and of this website",
    apiClasses: "One class for each API resource",
    storage: "How this website stores cases, bugs and runs",
    journey: "From a new customer to the first invoice",
    project: "The tests, the tools and the server of this project",
    website: "The website you are looking at",
    pageObjects: "Page objects, one class for each page",
    checks: "The checks behind every test",
    repository: "The public repository",
    pipelines: "Its pipelines",
  },
};
