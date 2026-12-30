import { matchPath } from "react-router";

/** What the detective says about one kind of page. */
export interface Guide {
  id: string;
  paths: string[];
  name: string;
  /** What the page is, and how to use it. */
  text: string;
  /** Ready questions for the bot, which must know the answers. */
  questions: string[];
}

const EXPLAIN = "Explain this page";
const OPEN_BUGS = "How many bugs are open?";
const LAST_RUN = "How did the last run end?";
const FAILED = "Which tests failed?";
const AUTOMATED = "How much is automated?";

/** The first match counts, so a form comes before the page of one record. */
const GUIDES: Guide[] = [
  {
    id: "dashboard",
    paths: ["/"],
    name: "Dashboard",
    text: "The case at a glance: who built this, how the code is designed, what the tests save, what they cover, where the bugs are and how the latest runs ended. The menu jumps to a part. Choose a site at the top to look at that one only, and move the sliders to try your own estimate.",
    questions: [EXPLAIN, LAST_RUN, OPEN_BUGS, AUTOMATED],
  },
  {
    id: "case-form",
    paths: ["/cases/new", "/cases/:id/edit"],
    name: "Test case form",
    text: "Write down what to check. A title and a page are enough to start. Then add steps, each with the result that you expect. Save keeps it in your own browser, so try anything you like.",
    questions: [EXPLAIN, "How do I undo a change?"],
  },
  {
    id: "bug-form",
    paths: ["/bugs/new", "/bugs/:id/edit"],
    name: "Bug form",
    text: "Describe the bug so that anyone can find it again: the steps, what should happen, and what happens instead. Link the test cases that it affects, then choose Save.",
    questions: [EXPLAIN, "How do I undo a change?"],
  },
  {
    id: "case",
    paths: ["/cases/:id"],
    name: "Test case",
    text: "Everything about one check: its steps, its bugs, and how its test ended lately. Choose Edit to change it or Archive to put it away. The history at the bottom can restore an older version.",
    questions: [EXPLAIN, "How do I edit this?", "How do I undo a change?"],
  },
  {
    id: "bug",
    paths: ["/bugs/:id"],
    name: "Bug",
    text: "One suspect up close: how to make it appear, what should happen, and which test cases it affects. You can change its status right here, or choose Edit for the rest.",
    questions: [EXPLAIN, "How do I edit this?", "What is a known defect?"],
  },
  {
    id: "cases",
    paths: ["/cases"],
    name: "Test cases",
    text: "Every check that we do on each site, and whether a test does it for us. Search or filter the list, click a row to see its steps, or choose New case to add one.",
    questions: [EXPLAIN, "How many test cases are there?", AUTOMATED, "How do I add a test case?"],
  },
  {
    id: "bugs",
    paths: ["/bugs"],
    name: "Bugs",
    text: "My favourite food! These are the real defects that we found. Filter them by severity or status, click one to see how to repeat it, or choose Report a bug to add one.",
    questions: [EXPLAIN, OPEN_BUGS, "Which pages have the most bugs?", "How do I report a bug?"],
  },
  {
    id: "plans",
    paths: ["/plans"],
    name: "Test plans",
    text: "Groups of test cases for one goal, such as a quick check before a release. Open a plan to see its cases and how many are automated. Choose New test plan to make your own, or change these. It all stays in your browser.",
    questions: [EXPLAIN, AUTOMATED, "How do I add a test plan?"],
  },
  {
    id: "run",
    paths: ["/runs/:id"],
    name: "Test run",
    text: "The evidence of one run. What failed comes first, with the error and the steps that led to it. Choose a status to see only those results, and follow the links to the test case or the bug behind a result.",
    questions: [EXPLAIN, "What is a known defect?", "What is a flaky test?"],
  },
  {
    id: "runs",
    paths: ["/runs"],
    name: "Test runs",
    text: "Each time the automated tests ran, newest first. The bar shows how the tests ended. Click a run to see every result, and why something failed.",
    questions: [EXPLAIN, LAST_RUN, FAILED],
  },
  {
    id: "map",
    paths: ["/map"],
    name: "Map",
    text: "The scene from above: every site that we test, and its pages. Drag to move around, use the buttons to zoom, and click a page to see its test cases.",
    questions: [EXPLAIN, "Which pages have the most bugs?"],
  },
  {
    id: "launcher",
    paths: ["/launcher"],
    name: "Launcher",
    text: "Choose a site, an environment and the tests, then Launch and watch them run. At the end you can download reports. It is a demo: the launch is simulated and tests nothing for real.",
    questions: [EXPLAIN, "How do I start a launch?", "What is staging?"],
  },
  {
    id: "integrations",
    paths: ["/integrations"],
    name: "Integrations",
    text: "The other services around a test project, and how work flows between them. Play a story, or choose a tool to see what it does. Those marked Used here really are part of this project, and the rest is an example.",
    questions: [EXPLAIN],
  },
  {
    id: "about",
    paths: ["/about"],
    // "About" alone would also be found in "tell me about bugs".
    name: "About Tomer",
    text: "The file on Tomer, who built all this. Choose a skill to see where it was used at work and where you can see it here. The jobs below mark it too. The CV is ready to download at the top.",
    questions: [EXPLAIN, "Who is Tomer?"],
  },
];

const LOST: Guide = {
  id: "lost",
  paths: [],
  name: "Lost",
  text: "The trail ends here: there is no page at this address. Use the menu at the top to get back.",
  questions: [EXPLAIN],
};

export function guideFor(pathname: string): Guide {
  return GUIDES.find(({ paths }) => paths.some((path) => matchPath(path, pathname))) ?? LOST;
}

/** The page that a question names, such as "What is the launcher for?". */
export function guideNamedIn(question: string): Guide | undefined {
  return GUIDES.find(
    ({ paths, name }) =>
      !paths.some((path) => path.includes(":")) && question.includes(name.toLowerCase()),
  );
}
