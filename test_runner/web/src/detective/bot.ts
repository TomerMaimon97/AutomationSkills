import {
  ApiError,
  type ApiClient,
  type BugContent,
  type CaseContent,
  type PageSummary,
  type Run,
  type RunList,
  type SiteName,
  type StoredRecord,
} from "../api/client";
import { label } from "../components/Value";
import { counted, SITES, words } from "../kinds/kind";
import { passTrend, resultCount, target, testTitle } from "../kinds/runs";
import { guideNamedIn, type Guide } from "./guide";

export interface Reply {
  text: string;
  /** Test cases and bugs in the text, which become links. */
  records?: string[];
  link?: { label: string; href: string };
  /** The bot did not understand the question. */
  isLost?: boolean;
}

interface Question {
  /** In lower case. */
  text: string;
  site: SiteName | "";
  signal: AbortSignal;
}

interface Rule {
  when: RegExp;
  answer: (question: Question) => Reply | Promise<Reply>;
}

const RECORD_ID = /\b(?:tc-\d+|bug-\d+|[a-z][a-z0-9]*-defect-\d+)\b/;
const MOST_LISTED = 5;

const say = (text: string, link?: Reply["link"]) => (): Reply => (link ? { text, link } : { text });

/** Answers from fixed texts and from the public data of our server. It uses no AI. */
export class Bot {
  /** The first rule that fits answers. Counting comes before "how do I", which is broader. */
  private readonly rules: Rule[] = [
    { when: RECORD_ID, answer: (question) => this.record(question) },
    {
      when: /who (is|made|built)\b.*\b(tomer|this|site|website)\b|\bcontact (tomer|him|you)\b|\b(hire|cv|resume)\b/,
      answer: say(
        "Tomer Maimon, a test automation and infrastructure engineer, built this website and its tests. The page about Tomer shows the skills and jobs behind it, and how to get in touch.",
        { label: "About Tomer", href: "/about" },
      ),
    },
    {
      when: /known (defect|bug)/,
      answer: say(
        "A known defect is a bug of the tested site that is already recorded here. Its test still checks for the right behaviour, so it fails as expected. The run shows that apart from new failures.",
      ),
    },
    {
      when: /\bflaky\b/,
      answer: say(
        "A flaky test sometimes passes and sometimes fails, although nothing changed. The latest results on the page of a test case show whether that happens.",
      ),
    },
    {
      when: /what (is|are|does|do) .*(staging|preprod|prod\b|production|environment)/,
      answer: say(
        "They are the copies of a site that we test. Staging is for new work, preprod is a private copy where heavy tests may run, and prod is what everyone uses.",
      ),
    },
    {
      when: /(how many|number of|count).*\bruns?\b/,
      answer: (question) => this.runCount(question),
    },
    { when: /automat/, answer: (question) => this.automation(question) },
    {
      when: /(which|what|where).*(most|worst|many).*bugs|most bugs/,
      answer: (question) => this.worstPages(question),
    },
    {
      when: /(how many|number of|count|any|are there).*(bugs?|defects?)|open bugs/,
      answer: (question) => this.openBugs(question),
    },
    {
      when: /(how many|number of|count).*(cases?|tests?|checks?)/,
      answer: (question) => this.caseCount(question),
    },
    {
      when: /how (do|can|to|does).*(launch|start|run)|start a (launch|run)/,
      answer: say(
        "Open the Launcher, choose the site, the environment and the tests, then choose Launch. It is a demo, so the launch is simulated.",
        { label: "Open the launcher", href: "/launcher" },
      ),
    },
    {
      when: /\b(undo|restore|earlier version|older version|history)\b/,
      answer: say(
        "Open the test case or bug and go to History at the bottom. Restore brings an older version back. To go back to how everything was, choose Undo all my changes in the list. Your changes are only in this browser.",
      ),
    },
    {
      when: /\b(archive|delete|remove|bring back)\b/,
      answer: say(
        "Open the test case or bug and choose Remove, or Archive to only put it away. For an archived one, switch on Archived only, open it and choose Bring back. Test plans have a Remove button too. It all happens only in your browser, and Undo all my changes brings back what was here before.",
      ),
    },
    {
      when: /\b(add|create|new|write|report)\b.*\b(bug|defect)/,
      answer: say(
        "Open Bugs and choose Report a bug. Give it a title and a page, describe the steps to repeat it, then choose Save. It is saved only in your browser.",
        { label: "Report a bug", href: "/bugs/new" },
      ),
    },
    {
      when: /\b(add|create|new|write|make)\b.*\bplans?\b/,
      answer: say(
        "Open Test plans and choose New test plan. Give it a name, choose its test cases, then choose Save. You can change the other plans too. It is saved only in your browser.",
        { label: "Open test plans", href: "/plans" },
      ),
    },
    {
      when: /\b(add|create|new|write)\b.*\b(case|test|check)/,
      answer: say(
        "Open Test cases and choose New case. Give it a title and a page, add the steps with their expected results, then choose Save. It is saved only in your browser.",
        { label: "New test case", href: "/cases/new" },
      ),
    },
    {
      when: /\b(edit|change|update)\b/,
      answer: say(
        "Open the test case or bug and choose Edit. You can change its status without that, on its own page. The history keeps the earlier versions, and your changes stay in this browser.",
      ),
    },
    { when: /\b(fail|failed|failing|fails|broke|broken)\b/, answer: (q) => this.failures(q) },
    {
      when: /(last|latest|newest|recent).*\bruns?\b|\brun\b.*(end|go|result)/,
      answer: (question) => this.lastRun(question),
    },
    {
      when: /who are you|your name|what can you|hoot/,
      answer: say(
        "Inspector Hoot, robot owl and bug hunter. I explain the pages, count cases and bugs, tell you how the last run ended, and look up an ID such as TC-0001.",
      ),
    },
    { when: /^(hi|hello|hey)\b/, answer: say("Hoot! What are we looking into?") },
    { when: /\bthank/, answer: say("Glad to help. I am going back to my rounds.") },
  ];

  constructor(
    private readonly api: ApiClient,
    private readonly guide: Guide,
    private readonly site: SiteName | "",
  ) {}

  async answer(typed: string, signal: AbortSignal): Promise<Reply> {
    const text = typed.toLowerCase().trim();
    const named = SITES.find(
      ({ value, label: name }) =>
        text.includes(name.toLowerCase()) || text.includes(value.replace("_", " ")),
    );
    const site = named ? (named.value as SiteName) : text.includes("sauce") ? "saucedemo" : this.site;
    const rule = this.rules.find(({ when }) => when.test(text));
    if (rule) return rule.answer({ text, site, signal });
    if (/this page|explain|\bhelp\b|\bhere\b/.test(text)) return { text: this.guide.text };
    const guide = guideNamedIn(text);
    if (guide) {
      return {
        text: guide.text,
        link: { label: `Open ${guide.name.toLowerCase()}`, href: guide.paths[0] ?? "/" },
      };
    }
    return {
      text: "I have no lead on that one. I know the pages, the numbers of cases and bugs, the last run, and any ID such as TC-0001.",
      isLost: true,
    };
  }

  private async pages({ site, signal }: Question): Promise<PageSummary[]> {
    const pages = await this.api.get<PageSummary[]>("/api/dashboard", signal);
    return pages.filter((page) => !site || page.site === site);
  }

  private async runs({ site, signal }: Question): Promise<RunList> {
    return this.api.get<RunList>(site ? `/api/runs?site=${site}` : "/api/runs", signal);
  }

  private async openBugs(question: Question): Promise<Reply> {
    const number = total(await this.pages(question), "open_bugs");
    return {
      text: `${counted(number, "bug")} ${number === 1 ? "is" : "are"} open or in progress${on(question.site)}.`,
      link: { label: "See the bugs", href: address("/bugs", question.site) },
    };
  }

  private async caseCount(question: Question): Promise<Reply> {
    const pages = await this.pages(question);
    return {
      text: `There ${total(pages, "cases") === 1 ? "is" : "are"} ${counted(total(pages, "cases"), "test case")}${on(question.site)}, and ${total(pages, "automated")} of them are automated.`,
      link: { label: "See the test cases", href: address("/cases", question.site) },
    };
  }

  private async automation(question: Question): Promise<Reply> {
    const pages = await this.pages(question);
    const cases = total(pages, "cases");
    if (cases === 0) return { text: `There are no test cases${on(question.site)} yet.` };
    const automated = total(pages, "automated");
    const share = Math.round((100 * automated) / cases);
    return {
      text: `${automated} of ${counted(cases, "test case")}${on(question.site)} are automated, which is ${share}%.`,
      link: { label: "See the test cases", href: address("/cases", question.site) },
    };
  }

  private async worstPages(question: Question): Promise<Reply> {
    const worst = (await this.pages(question))
      .filter((page) => page.open_bugs > 0)
      .sort((one, other) => other.open_bugs - one.open_bugs)
      .slice(0, MOST_LISTED);
    if (worst.length === 0) return { text: `No page${on(question.site)} has an open bug.` };
    const lines = worst.map(
      ({ site, page, open_bugs }) =>
        `- ${words(page)}${question.site ? "" : ` of ${label(site, SITES)}`}: ${open_bugs}`,
    );
    return {
      text: ["The pages with the most open bugs:", ...lines].join("\n"),
      link: { label: "See the bugs", href: address("/bugs", question.site) },
    };
  }

  private async runCount(question: Question): Promise<Reply> {
    const { total: number } = await this.runs(question);
    return {
      text: `${counted(number, "test run")} ${number === 1 ? "is" : "are"} stored${on(question.site)}.`,
      link: { label: "See the test runs", href: address("/runs", question.site) },
    };
  }

  private async lastRun(question: Question): Promise<Reply> {
    const { items } = await this.runs(question);
    const run = items[0];
    if (!run) return noRuns(question.site);
    const failed = (run.counts.failed ?? 0) + (run.counts.broken ?? 0);
    return {
      text: `The last run was ${target(run)}, with ${counted(resultCount(run), "test")}: ${passTrend(run, items)}. ${failed === 0 ? "Nothing failed unexpectedly." : `${counted(failed, "test")} failed.`}`,
      link: { label: "Open the run", href: `/runs/${run.id}` },
    };
  }

  private async failures(question: Question): Promise<Reply> {
    const { items } = await this.runs(question);
    const [latest] = items;
    if (!latest) return noRuns(question.site);
    const run = await this.api.get<Run>(`/api/runs/${latest.id}`, question.signal);
    const failed = run.results.filter(({ status }) => status === "failed" || status === "broken");
    const link = { label: "Open the run", href: `/runs/${run.id}` };
    if (failed.length === 0) {
      return { text: `No test failed unexpectedly in the last run, ${target(run)}.`, link };
    }
    const listed = failed.slice(0, MOST_LISTED);
    const lines = listed.map(
      ({ test, case_id }) => `- ${testTitle(test)}${case_id ? ` (${case_id})` : ""}`,
    );
    if (failed.length > listed.length) lines.push(`- and ${failed.length - listed.length} more`);
    return {
      text: [`Failed in the last run, ${target(run)}:`, ...lines].join("\n"),
      records: listed.flatMap(({ case_id }) => case_id ?? []),
      link,
    };
  }

  private async record({ text, signal }: Question): Promise<Reply> {
    const typed = (RECORD_ID.exec(text)?.[0] ?? "").toUpperCase();
    // "TC-2" means TC-0002.
    const id = typed.replace(/^TC-(\d+)$/, (_, number: string) => `TC-${number.padStart(4, "0")}`);
    try {
      return { text: await this.described(id, signal), records: [id] };
    } catch (error) {
      if (!(error instanceof ApiError) || error.status !== 404) throw error;
      return { text: `There is no ${id} in my files.` };
    }
  }

  private async described(id: string, signal: AbortSignal): Promise<string> {
    if (id.startsWith("TC-")) {
      const path = `/api/cases/${id}`;
      const { content, linked_test } = await this.api.get<StoredRecord<CaseContent>>(path, signal);
      return `${id}: ${content.title}. It checks the ${words(content.page).toLowerCase()} page of ${label(content.site, SITES)}, and is ${linked_test ? "automated" : "not automated"}.`;
    }
    const { content } = await this.api.get<StoredRecord<BugContent>>(`/api/bugs/${id}`, signal);
    const status = words(content.status ?? "open").toLowerCase();
    return `${id}: ${content.title}. A bug on the ${words(content.page).toLowerCase()} page of ${label(content.site, SITES)}. Status: ${status}.`;
  }
}

function total(pages: PageSummary[], field: "cases" | "automated" | "open_bugs"): number {
  return pages.reduce((sum, page) => sum + page[field], 0);
}

function on(site: SiteName | ""): string {
  return site ? ` for ${label(site, SITES)}` : "";
}

function address(path: string, site: SiteName | ""): string {
  return site ? `${path}?site=${site}` : path;
}

function noRuns(site: SiteName | ""): Reply {
  return { text: `There are no test runs${on(site)} yet.` };
}
