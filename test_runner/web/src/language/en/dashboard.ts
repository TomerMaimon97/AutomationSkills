import { counted } from "./common";

export const dashboard = {
  menu: "Sections of the dashboard",
  sections: {
    overview: "Overview",
    tomer: "About me",
    project: "Project",
    code: "Code",
    benefits: "Benefits",
    coverage: "Coverage",
    bugs: "Bugs",
    runs: "Runs",
    howItWorks: "How it works",
  },
  notLoaded: "The dashboard could not be loaded",
  introduction: {
    title: "I’m Tomer, and this is my QA and test automation at work",
    text: "I’m a QA, test automation and infrastructure engineer. On this website I show my own project: tests that use real web shops as a careful customer would, the bugs they find, and the code behind them.",
    seeCode: "See the code on GitHub",
    watchLaunch: "Watch a demo launch",
    about: "About me",
  },
  live: {
    name: "Watch a test find a bug",
    pause: "Pause the test",
    play: "Play the test",
    playAgain: "Play the test again",
    steps: {
      open: "Open the shop, whose list is slow",
      search: "Search for pliers",
      check: "See only pliers",
      late: "The slow first list arrives",
      found: "Bug: it replaces the search results",
    },
    record: "A real bug: {bug}, checked by {test}.",
  },
  figures: {
    cases: "Test cases",
    automated: "Automated",
    openBugs: "Open bugs",
    latestRun: "Tests in the latest run",
    onPages: (pages: number) => `On ${counted(pages, "page")}`,
    ofCases: (automated: number, cases: number) => `${automated} of ${counted(cases, "case")}`,
    noRuns: "No runs",
    noneUploaded: "None uploaded yet",
    runIn: (target: string, time: string) => `${target}, in ${time}`,
  },
  creator: {
    title: "Who I am",
    text: "I’m Tomer Maimon, a QA, test automation and infrastructure engineer.",
    work: "I build test frameworks from the ground up, make existing ones faster and more reliable, and bring AI agents into the daily work of QA. I started in QA in 2023, and have worked on web, mobile, voice and blockchain systems.",
    project:
      "I designed this project and wrote code for it, with Claude as an assistant. It shows in the open how I work.",
    companies: "Companies I worked for",
    career: "See my full career",
    skillsTitle: "Skills this project shows",
    whereToSee: (skill: string) => `See where I used it: ${skill}`,
    skills: {
      oop: {
        name: "OOP and design patterns",
        text: "Pages, checks and tools are classes with one job each.",
      },
      infrastructure: {
        name: "Test infrastructure",
        text: "One framework tests three sites in several environments, and two options choose them.",
      },
      api: {
        name: "APIs and databases",
        text: "Tests check the answers and access rules of two APIs, and this website keeps its records in PostgreSQL.",
      },
      security: {
        name: "Security testing",
        text: "Penetration tests and an OWASP ZAP scan, run on private copies.",
      },
      python: {
        name: "Python and TypeScript",
        text: "Strictly typed Python for the tests and the server, TypeScript for this website.",
      },
      agents: {
        name: "AI agents",
        text: "Claude agents help plan, write and review tests, under written rules.",
      },
    },
  },
  project: {
    title: "What the project does",
    text: "It tests two web shops, Toolshop and SauceDemo, and this website itself. Every test of a site belongs to a written test case. When a test finds a real bug, the bug gets a record with steps to repeat it, and the test keeps checking until it is fixed.",
    kinds: {
      ui: { name: "UI", text: "Search, filters, forms, cart and checkout, in a real browser." },
      api: { name: "API", text: "Data, roles, limits, and requests that must be refused." },
      e2e: {
        name: "End-to-end",
        text: "A new customer registers, buys a product and finds the invoice.",
      },
      accessibility: {
        name: "Accessibility",
        text: "Scans with axe-core for severe problems.",
      },
      security: {
        name: "Security",
        text: "Other people’s data, hostile input and closed pages.",
      },
      load: { name: "Load", text: "Many visitors searching at once, on a private copy." },
    },
  },
  code: {
    title: "How the code is designed",
    text: "The project is object-oriented and follows the Page Object Model: a test says what to check, and classes know how. Scroll to see each principle take shape. Its name opens the code.",
    principlesLabel: "The principles",
    principles: {
      inheritance: {
        name: "Inheritance",
        text: "Every page builds on one base page. Cases and bugs share one more, so what they have in common is written once.",
      },
      encapsulation: {
        name: "Encapsulation",
        text: "A test calls “sign in”. Only the login page knows its fields and buttons, so a redesign changes one file.",
      },
      composition: {
        name: "Composition",
        text: "The checkout page is put together from four steps, and each is a class of its own.",
      },
      abstraction: {
        name: "Abstraction",
        text: "Checks need only something that acts like an answer, not a certain tool.",
      },
      responsibility: {
        name: "Single responsibility",
        text: "One class per file, with one job. A unit test fails when a file holds more.",
      },
      factory: {
        name: "Factory",
        text: "One class, Verify, builds the right check for a page, an answer or a value.",
      },
      facade: {
        name: "Facade",
        text: "One manager per site gives a test everything it needs, and sets up each part only when used.",
      },
      adapter: {
        name: "Adapter",
        text: "Playwright, Locust and other tools sit behind my own classes, so one can be replaced in one place.",
      },
    },
    checked:
      "Checked before every commit: strict types with mypy, code rules with Ruff, the size of files and functions, and a scan for secrets.",
    foldersTitle: "Inside the repository",
    foldersText:
      "AutomationSkills is a public Python project, built on pytest and Playwright. Each part has one job:",
    folders: {
      tests: "What to check: UI, API, end-to-end, accessibility, security and load tests.",
      src: "How each page and API works, in one class per page.",
      utilities: "The shared checks, and the only code that touches outside tools.",
      resources: "Test data, and a copy of every test case and bug.",
      test_runner: "This website and its server.",
      ".claude": "The AI skills and agents that help plan, write and review the tests.",
    },
  },
  benefits: {
    title: "What the tests save",
    text: "Checking by hand costs the same every time. A test costs time once, and then repeats the check by itself.",
    noTests: "This site has no automated tests yet, so they save nothing.",
    estimate: "Estimate",
    byHand: "Checking one case by hand",
    runs: "Runs of all cases",
    writing: "Writing one automated test",
    perWeek: (number: number) => `${number} a week`,
    neverPaid: "With these values, the tests do not pay for themselves within a year.",
    paid: (months: number, saved: string) =>
      `The tests pay for themselves ${months < 1 ? "in less than a month" : `in about ${counted(Math.round(months), "month")}`}, then save ${saved} a month.`,
    firstYear: (saved: string) => `${saved} saved in the first year.`,
    note: (cases: number, minutes: number) =>
      `Counts the ${counted(cases, "automated case")} here, and ${minutes} minutes a month to keep each test working. These times are assumptions, not measurements, so try your own.`,
    after: (months: number) => `After ${counted(months, "month")}`,
    byHandHours: (hours: string) => `By hand: ${hours}`,
    automatedHours: (hours: string) => `Automated: ${hours}`,
    monthToRead: "Month to read",
    reading: (months: number, byHand: string, automated: string) =>
      `After ${counted(months, "month")}: ${byHand} by hand, ${automated} automated`,
    paidBack: "Paid back",
    start: "Start",
  },
  coverage: {
    title: "What the tests cover",
    ofSite:
      "The fuller a page, the more of its cases are automated. Choose one to see its cases.",
    ofAll: "The fuller a site, the more of its cases are automated. Choose one to see its pages.",
    openBugs: (number: number) => (number ? counted(number, "open bug") : "No open bugs"),
  },
  bugs: {
    title: "Where the bugs are",
    text: "Real defects found while testing, by the part of the site at fault and by page.",
    part: "Part of the site at fault",
    none: "No open bugs.",
    more: (pages: number) => `${counted(pages, "more page")} with bugs`,
  },
  runs: {
    title: "How the tests ended",
    text: "Staging has bugs on purpose, so tests that fail there can be right.",
    latest: "Latest runs",
    details: (target: string, started: string, time: string) => `${target}, ${started}, in ${time}`,
    noneYet: "No runs yet. They appear here once the results of a test run are uploaded.",
  },
  howItWorks: {
    text: "Four steps, from a test case to a bug.",
    steps: {
      case: { name: "Test case", text: "Says what to check on a page, and why." },
      test: { name: "Automated test", text: "Checks it with Playwright, under the case's ID." },
      run: { name: "Test run", text: "Uploads how every test ended." },
      bug: {
        name: "Bug",
        text: "Records a real defect, linked to the cases that it affects.",
      },
    },
  },
};
