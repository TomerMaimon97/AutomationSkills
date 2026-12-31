import { counted } from "./common";

const EXPLAIN = "Explain this page";
const OPEN_BUGS = "How many bugs are open?";
const LAST_RUN = "How did the last run end?";
const FAILED = "Which tests failed?";
const AUTOMATED = "How much is automated?";
const UNDO = "How do I undo a change?";
const EDIT = "How do I edit this?";
const KNOWN_DEFECT = "What is a known defect?";
const MOST_BUGS = "Which pages have the most bugs?";

const forSite = (site: string) => (site ? ` for ${site}` : "");

export const detective = {
  name: "Inspector Hoot",
  ask: "Ask Inspector Hoot",
  walk: "Let Inspector Hoot walk",
  rest: "Let Inspector Hoot rest",
  shrink: "Shrink Inspector Hoot",
  bringBack: "Bring Inspector Hoot back",
  bubble: {
    label: (page: string) => `About this page: ${page}`,
    close: "Close the explanation",
    ask: "Ask me something",
  },
  chat: {
    whoAnswers: "Who answers",
    bot: "Bot",
    ai: "AI",
    greeting: "Hoot! Ask me about this page, or about the cases, bugs and runs.",
    waiting: "Looking through my files.",
    askAi: "Ask the AI instead",
    aiGreeting:
      "The AI reads the results and explains them. It also knows Tomer and this project. It does not remember earlier questions.",
    /** One after the other while the AI works. `label` is for screen readers. */
    thinking: {
      label: "The AI is thinking. This can take up to a minute.",
      reading: "Reading the test results…",
      looking: "Looking for the evidence…",
      writing: "Writing the answer…",
      still: "Still thinking. This can take up to a minute…",
    },
    aiNote:
      "Questions go to OpenRouter and NVIDIA, which may keep them and learn from them. Leave out anything private. Answers can be wrong.",
    conversation: "Conversation",
    noAnswer: "There is no answer",
    question: "Your question",
    send: "Ask",
  },
  /** Ready questions for the AI. The server has English texts of its own for all but the last two. */
  aiQuestions: {
    run_summary: "Summarise this run",
    run_priorities: "Which failures matter most?",
    run_changes: "What changed since the last run?",
    failure_cause: "Why did this fail?",
    failure_known: "Is this a known bug?",
    attention: "What needs attention first?",
    gaps: "Which pages need more tests?",
    onlyAbout: (question: string, site: string) => `${question} Only about ${site}.`,
  },
  /** What the detective says about each kind of page. The bot must know the answers to `questions`. */
  guides: {
    dashboard: {
      name: "Dashboard",
      text: "The case at a glance: who built this, how the code is designed, what the tests save, what they cover, where the bugs are and how the latest runs ended. The menu jumps to a part. Choose a site at the top to look at that one only, and move the sliders to try your own estimate.",
      questions: [EXPLAIN, LAST_RUN, OPEN_BUGS, AUTOMATED],
    },
    "case-form": {
      name: "Test case form",
      text: "Write down what to check. A title and a page are enough to start. Then add steps, each with the result that you expect. Save keeps it in your own browser, so try anything you like.",
      questions: [EXPLAIN, UNDO],
    },
    "bug-form": {
      name: "Bug form",
      text: "Describe the bug so that anyone can find it again: the steps, what should happen, and what happens instead. Link the test cases that it affects, then choose Save.",
      questions: [EXPLAIN, UNDO],
    },
    case: {
      name: "Test case",
      text: "Everything about one check: its steps, its bugs, and how its test ended lately. Choose Edit to change it or Archive to put it away. The history at the bottom can restore an older version.",
      questions: [EXPLAIN, EDIT, UNDO],
    },
    bug: {
      name: "Bug",
      text: "One suspect up close: how to make it appear, what should happen, and which test cases it affects. You can change its status right here, or choose Edit for the rest.",
      questions: [EXPLAIN, EDIT, KNOWN_DEFECT],
    },
    cases: {
      name: "Test cases",
      text: "Every check that we do on each site, and whether a test does it for us. Search or filter the list, click a row to see its steps, or choose New case to add one.",
      questions: [EXPLAIN, "How many test cases are there?", AUTOMATED, "How do I add a test case?"],
    },
    bugs: {
      name: "Bugs",
      text: "My favourite food! These are the real defects that we found. Filter them by severity or status, click one to see how to repeat it, or choose Report a bug to add one.",
      questions: [EXPLAIN, OPEN_BUGS, MOST_BUGS, "How do I report a bug?"],
    },
    plans: {
      name: "Test plans",
      text: "Groups of test cases for one goal, such as a quick check before a release. Open a plan to see its cases and how many are automated. Choose New test plan to make your own, or change these. It all stays in your browser.",
      questions: [EXPLAIN, AUTOMATED, "How do I add a test plan?"],
    },
    run: {
      name: "Test run",
      text: "The evidence of one run. What failed comes first, with the error and the steps that led to it. Choose a status to see only those results, and follow the links to the test case or the bug behind a result.",
      questions: [EXPLAIN, KNOWN_DEFECT, "What is a flaky test?"],
    },
    runs: {
      name: "Test runs",
      text: "Each time the automated tests ran, newest first. The bar shows how the tests ended. Click a run to see every result, and why something failed.",
      questions: [EXPLAIN, LAST_RUN, FAILED],
    },
    map: {
      name: "Map",
      text: "The scene from above: every site that we test, and its pages. On a wide screen, drag to move around and use the buttons to zoom. Choose a page to see its test cases.",
      questions: [EXPLAIN, MOST_BUGS],
    },
    launcher: {
      name: "Launcher",
      text: "Choose a site, an environment and the tests, then Launch and watch them run. At the end you can download reports. It is a demo: the launch is simulated and tests nothing for real.",
      questions: [EXPLAIN, "How do I start a launch?", "What is staging?"],
    },
    integrations: {
      name: "Integrations",
      text: "The other services around a test project, and how work flows between them. Play a story, or choose a tool to see what it does. Those marked Used here really are part of this project, and the rest is an example.",
      questions: [EXPLAIN],
    },
    about: {
      // "About" alone would also be found in "tell me about bugs".
      name: "About Tomer",
      text: "The file on Tomer, who built all this. Choose a skill to see where it was used at work and where you can see it here. The jobs below mark it too. The CV is ready to download at the top.",
      questions: [EXPLAIN, "Who is Tomer?"],
    },
    lost: {
      name: "Lost",
      text: "The trail ends here: there is no page at this address. Use the menu at the top to get back.",
      questions: [EXPLAIN],
    },
  },
  bot: {
    /** What people type, in lower case. The order in which they are tried is in detective/bot.ts. */
    patterns: {
      whoBuilt:
        /who (is|made|built)\b.*\b(tomer|this|site|website)\b|\bcontact (tomer|him|you)\b|\b(hire|cv|resume)\b/,
      knownDefect: /known (defect|bug)/,
      flaky: /\bflaky\b/,
      environments: /what (is|are|does|do) .*(staging|preprod|prod\b|production|environment)/,
      runCount: /(how many|number of|count).*\bruns?\b/,
      automation: /automat/,
      worstPages: /(which|what|where).*(most|worst|many).*bugs|most bugs/,
      openBugs: /(how many|number of|count|any|are there).*(bugs?|defects?)|open bugs/,
      caseCount: /(how many|number of|count).*(cases?|tests?|checks?)/,
      launch: /how (do|can|to|does).*(launch|start|run)|start a (launch|run)/,
      undo: /\b(undo|restore|earlier version|older version|history)\b/,
      remove: /\b(archive|delete|remove|bring back)\b/,
      addBug: /\b(add|create|new|write|report)\b.*\b(bug|defect)/,
      addPlan: /\b(add|create|new|write|make)\b.*\bplans?\b/,
      addCase: /\b(add|create|new|write)\b.*\b(case|test|check)/,
      edit: /\b(edit|change|update)\b/,
      failures: /\b(fail|failed|failing|fails|broke|broken)\b/,
      lastRun: /(last|latest|newest|recent).*\bruns?\b|\brun\b.*(end|go|result)/,
      whoAreYou: /who are you|your name|what can you|hoot/,
      hello: /^(hi|hello|hey)\b/,
      thanks: /\bthank/,
      explain: /this page|explain|\bhelp\b|\bhere\b/,
    },
    answers: {
      whoBuilt:
        "Tomer Maimon, a QA, test automation and infrastructure engineer, built this website and its tests. The page about Tomer shows the skills and jobs behind it, and how to get in touch.",
      knownDefect:
        "A known defect is a bug of the tested site that is already recorded here. Its test still checks for the right behaviour, so it fails as expected. The run shows that apart from new failures.",
      flaky:
        "A flaky test sometimes passes and sometimes fails, although nothing changed. The latest results on the page of a test case show whether that happens.",
      environments:
        "They are the copies of a site that we test. Staging is for new work, preprod is a private copy where heavy tests may run, and prod is what everyone uses.",
      launch:
        "Open the Launcher, choose the site, the environment and the tests, then choose Launch. It is a demo, so the launch is simulated.",
      undo: "Open the test case or bug and go to History at the bottom. Restore brings an older version back. To go back to how everything was, choose Undo all my changes in the list. Your changes are only in this browser.",
      remove:
        "Open the test case or bug and choose Remove, or Archive to only put it away. For an archived one, switch on Archived only, open it and choose Bring back. Test plans have a Remove button too. It all happens only in your browser, and Undo all my changes brings back what was here before.",
      addBug:
        "Open Bugs and choose Report a bug. Give it a title and a page, describe the steps to repeat it, then choose Save. It is saved only in your browser.",
      addPlan:
        "Open Test plans and choose New test plan. Give it a name, choose its test cases, then choose Save. You can change the other plans too. It is saved only in your browser.",
      addCase:
        "Open Test cases and choose New case. Give it a title and a page, add the steps with their expected results, then choose Save. It is saved only in your browser.",
      edit: "Open the test case or bug and choose Edit. You can change its status without that, on its own page. The history keeps the earlier versions, and your changes stay in this browser.",
      whoAreYou:
        "Inspector Hoot, robot owl and bug hunter. I explain the pages, count cases and bugs, tell you how the last run ended, and look up an ID such as TC-0001.",
      hello: "Hoot! What are we looking into?",
      thanks: "Glad to help. I am going back to my rounds.",
      lost: "I have no lead on that one. I know the pages, the numbers of cases and bugs, the last run, and any ID such as TC-0001.",
    },
    links: {
      about: "About Tomer",
      launcher: "Open the launcher",
      newBug: "Report a bug",
      plans: "Open test plans",
      newCase: "New test case",
      bugs: "See the bugs",
      cases: "See the test cases",
      runs: "See the test runs",
      run: "Open the run",
      open: (page: string) => `Open ${page.toLowerCase()}`,
    },
    /** `site` is empty for all sites. */
    openBugs: (number: number, site: string) =>
      `${counted(number, "bug")} ${number === 1 ? "is" : "are"} open or in progress${forSite(site)}.`,
    caseCount: (cases: number, automated: number, site: string) =>
      `There ${cases === 1 ? "is" : "are"} ${counted(cases, "test case")}${forSite(site)}, and ${automated} of them are automated.`,
    noCases: (site: string) => `There are no test cases${forSite(site)} yet.`,
    automated: (automated: number, cases: number, share: number, site: string) =>
      `${automated} of ${counted(cases, "test case")}${forSite(site)} are automated, which is ${share}%.`,
    noOpenBugs: (site: string) => `No page${forSite(site)} has an open bug.`,
    worstPages: "The pages with the most open bugs:",
    pageOfSite: (page: string, site: string) => `${page} of ${site}`,
    runCount: (number: number, site: string) =>
      `${counted(number, "test run")} ${number === 1 ? "is" : "are"} stored${forSite(site)}.`,
    noRuns: (site: string) => `There are no test runs${forSite(site)} yet.`,
    lastRun: (target: string, tests: number, passed: string, failed: number) =>
      `The last run was ${target}, with ${counted(tests, "test")}: ${passed}. ${failed === 0 ? "Nothing failed unexpectedly." : `${counted(failed, "test")} failed.`}`,
    noFailures: (target: string) => `No test failed unexpectedly in the last run, ${target}.`,
    failures: (target: string) => `Failed in the last run, ${target}:`,
    andMore: (number: number) => `and ${number} more`,
    noRecord: (id: string) => `There is no ${id} in my files.`,
    testCase: (id: string, title: string, page: string, site: string, isAutomated: boolean) =>
      `${id}: ${title}. It checks the ${page} page of ${site}, and is ${isAutomated ? "automated" : "not automated"}.`,
    bug: (id: string, title: string, page: string, site: string, status: string) =>
      `${id}: ${title}. A bug on the ${page} page of ${site}. Status: ${status.toLowerCase()}.`,
  },
};
