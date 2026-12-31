export const integrations = {
  title: "Integrations",
  intro:
    "The services that an automation repository works with, from a new test to a released fix. Through MCP, an AI agent such as Claude can use each of them directly. “Used here” means that this project uses the service itself, not its MCP server. The others are examples.",
  sections: {
    together: "Together",
    company: "Company",
    agents: "AI agents",
    providers: "AI providers",
    services: "Services",
  },
  list: {
    title: "All services",
    part: "Part of the work",
    onlyUsed: "Used here only",
    noneUsed: "This project uses none of the services in this part.",
    show: "Show in the flow",
    showOne: (service: string) => `Show in the flow: ${service}`,
  },
  flow: {
    title: "How it works together",
    play: "Play the animation",
    pause: "Pause the animation",
    back: "Results go back into the next plan",
    point: "Point at a step to read what it does.",
    note: "This is an example of a team’s setup. In this project the pipeline is started by hand, and there is no nightly run. Choose a step to find its tool in the bigger flow below.",
    stages: { plan: "Plan", start: "Start", run: "Run", report: "Report", notify: "Notify" },
    steps: {
      plan: {
        name: "Tuskr",
        text: "Plans the cycle",
        detail: "Holds the test cases, and groups those of this cycle into a plan.",
      },
      hand: {
        name: "By hand",
        text: "One test or a suite",
        detail: "A tester starts one test or a suite, for example while writing it.",
      },
      pipeline: {
        name: "CI/CD",
        text: "GitHub Actions or Jenkins",
        detail: "A pipeline tests every change before it is merged.",
      },
      nightly: {
        name: "Nightly",
        text: "Every night, by schedule",
        detail: "The full set runs while nobody works, so the results wait in the morning.",
      },
      browser: {
        name: "Playwright",
        text: "Runs the tests with pytest",
        detail: "Opens the site in a browser and checks it as a visitor would.",
      },
      report: {
        name: "Allure",
        text: "Shows every step",
        detail: "Turns the results into a report, with the log and picture of each failure.",
      },
      results: {
        name: "Tuskr",
        text: "Records the results",
        detail: "Marks each case of the plan as passed or failed.",
      },
      bug: {
        name: "Jira",
        text: "Opens a bug",
        detail: "A failure that is a real defect becomes a bug with steps to repeat it.",
      },
      email: {
        name: "Gmail",
        text: "Emails the summary",
        detail: "People who do not follow every run get one email about it.",
      },
      message: {
        name: "Slack",
        text: "Tells the team",
        detail: "The team reads what failed where it already talks.",
      },
      date: {
        name: "Calendar",
        text: "Books the next cycle",
        detail: "The next cycle gets a date that suits the team.",
      },
    },
  },
  agents: {
    title: "Works with Claude Code, Codex and other agents",
    intro:
      "Through an MCP server, an AI agent could review test runs, explain failures and create test plans here, while it works on your code. The server is part of this project’s code, but it is not switched on: the address and these conversations are made up.",
    agent: "Agent",
    anyOther: "Any other agent",
    task: "Task",
    you: "You",
    yourAgent: "Your agent",
    again: "Play again",
    tasks: {
      review: {
        name: "Review run",
        question: "Review the latest Toolshop run. Can we release?",
        answer:
          "Not yet. One test that passed in run 41 now fails: TC-0125, on the checkout page. The other failures are known defects.",
      },
      analyse: {
        name: "Explain failure",
        question: "Why does TC-0125 fail?",
        answer:
          "It is a real bug, not an unstable test. Confirming twice creates two invoices for one cart, as CHECKOUT-DEFECT-01 describes. I can start on a fix in the code.",
      },
      plan: {
        name: "Create plan",
        question: "Make a test plan for the checkout before Friday’s release.",
        answer:
          "The plan “Checkout release” is ready. It starts with TC-0124 and TC-0125, because both cover open bugs. Shall I run it on staging?",
      },
    },
    toolGroups: { review: "Review", analyse: "Analyse", create: "Create" },
    tools: {
      list_runs: "Finds the latest runs of a site.",
      read_run: "Shows what did not pass in a run, and the recorded bugs.",
      list_test_plans: "Shows each plan and how much of it is automated.",
      list_test_cases: "Finds cases by title, site, page or level.",
      read_test_case: "Shows one case with its steps.",
      list_bugs: "Finds the bugs of a page or a test case.",
      read_bug: "Shows one bug and how to reproduce it.",
      analyse_failure: "Collects what is known about a failed test.",
      compare_runs: "Shows what is new since the run before.",
      find_gaps: "Lists requirements that no test covers.",
      create_test_case: "Adds a case with its steps.",
      create_bug: "Records a defect, linked to its cases.",
      create_test_plan: "Planned: groups cases into a new plan.",
      start_run: "Planned: runs a plan on a chosen environment.",
    },
  },
  providers: {
    title: "AI that reads the results",
    /** `{run}` becomes a link with the text of `introRun`. */
    intro:
      "Through its API, an AI model can analyse a report, compare test runs and help to locate an issue. The answers here are made up. For a real one, open a {run} and ask the detective.",
    introRun: "test run",
    job: "Job for the AI",
    gets: "What it gets",
    answers: "What it answers",
    note: "An AI can be wrong, so a person checks the answer before a bug is opened. Passwords, tokens and personal data are left out of what is sent.",
    jobs: {
      report: {
        name: "Analyse a report",
        results: "The results of the Allure report, as text",
        details: "The tests that did not pass, with their messages",
        context: "The bugs that are already recorded",
        answer:
          "Three of 84 tests failed, all at the checkout. Two are a known bug. The third is new, so start there: the total ignores the discount.",
      },
      runs: {
        name: "Compare test runs",
        results: "The counts of this run and of the one before",
        details: "What newly fails, still fails and is fixed, compared by code",
        context: "The environment and the commit of both runs",
        answer:
          "Login is fixed. One checkout test fails for the first time, and only on staging. It passed on the commit before, so the last change is the likely cause.",
      },
      issue: {
        name: "Locate the issue",
        results: "The step that failed, with its message and log",
        details: "The test case, and how the test ended before",
        context: "The code that changed since it last passed",
        answer:
          "The page shows what the API returns, so the fault is in the API. The change to the cart rounds the price before the discount. Check that line first.",
      },
    },
    texts: {
      openRouter:
        "Reaches the models of many providers with one key. The detective on this website asks through it.",
      nvidia:
        "Its free Nemotron models write the detective’s answers, through OpenRouter. It also has an API of its own.",
      openAi: "The GPT models can read the log of a failure together with its screenshot.",
      claude:
        "The Claude models can read a long log beside the code of the test, to find the line at fault.",
      gemini: "The Gemini models can also watch the video of a failed browser test.",
      mistral: "A European provider. A company can also run its open models on its own servers.",
      ollama:
        "Runs open models on your own computer, so that logs and reports never have to leave it.",
    },
  },
};
