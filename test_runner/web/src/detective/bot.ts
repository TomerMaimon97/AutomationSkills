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
import { nameOf, SITES, valueText, words } from "../kinds/kind";
import { passTrend, resultCount, target, testTitle } from "../kinds/runs";
import type { Texts } from "../language/en";
import { ENGLISH, type Language } from "../language/languages";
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

type BotTexts = Texts["detective"]["bot"];

interface Rule {
  when: keyof BotTexts["patterns"];
  answer: (question: Question) => Reply | Promise<Reply>;
}

const RECORD_ID = /\b(?:tc-\d+|bug-\d+|[a-z][a-z0-9]*-defect-\d+)\b/;
const MOST_LISTED = 5;

/** Answers from fixed texts and from the public data of our server. It uses no AI. */
export class Bot {
  /** The first rule that fits answers. Counting comes before "how do I", which is broader. */
  private readonly rules: Rule[];
  private readonly texts: BotTexts;

  constructor(
    private readonly api: ApiClient,
    private readonly guide: Guide,
    private readonly site: SiteName | "",
    private readonly language: Language,
  ) {
    this.texts = language.texts.detective.bot;
    const { links } = this.texts;
    this.rules = [
      this.fixed("whoBuilt", { label: links.about, href: "/about" }),
      this.fixed("knownDefect"),
      this.fixed("flaky"),
      this.fixed("environments"),
      { when: "runCount", answer: (question) => this.runCount(question) },
      { when: "automation", answer: (question) => this.automation(question) },
      { when: "worstPages", answer: (question) => this.worstPages(question) },
      { when: "openBugs", answer: (question) => this.openBugs(question) },
      { when: "caseCount", answer: (question) => this.caseCount(question) },
      this.fixed("launch", { label: links.launcher, href: "/launcher" }),
      this.fixed("undo"),
      this.fixed("remove"),
      this.fixed("addBug", { label: links.newBug, href: "/bugs/new" }),
      this.fixed("addPlan", { label: links.plans, href: "/plans" }),
      this.fixed("addCase", { label: links.newCase, href: "/cases/new" }),
      this.fixed("edit"),
      { when: "failures", answer: (question) => this.failures(question) },
      { when: "lastRun", answer: (question) => this.lastRun(question) },
      this.fixed("whoAreYou"),
      this.fixed("hello"),
      this.fixed("thanks"),
    ];
  }

  async answer(typed: string, signal: AbortSignal): Promise<Reply> {
    const text = typed.toLowerCase().trim();
    const named = SITES.find(
      (value) => text.includes(nameOf(value).toLowerCase()) || text.includes(value.replace("_", " ")),
    );
    const site = named ? (named as SiteName) : text.includes("sauce") ? "saucedemo" : this.site;
    const question = { text, site, signal };
    if (RECORD_ID.test(text)) return this.record(question);
    // Visitors of another language may still ask in English.
    for (const { texts } of new Set([this.language, ENGLISH])) {
      const { patterns } = texts.detective.bot;
      const rule = this.rules.find(({ when }) => patterns[when].test(text));
      if (rule) return rule.answer(question);
      if (patterns.explain.test(text)) return { text: this.guide.text };
      const guide = guideNamedIn(text, texts);
      if (guide) return this.explained(guide);
    }
    return { text: this.texts.answers.lost, isLost: true };
  }

  /** A rule whose answer is always the same. */
  private fixed(when: keyof BotTexts["patterns"] & keyof BotTexts["answers"], link?: Reply["link"]): Rule {
    const text = this.texts.answers[when];
    return { when, answer: () => (link ? { text, link } : { text }) };
  }

  /** The guide of another page, in the language of the visitor. */
  private explained({ id, paths }: Guide): Reply {
    const { name, text } = this.language.texts.detective.guides[id];
    return { text, link: { label: this.texts.links.open(name), href: paths[0] ?? "/" } };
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
      text: this.texts.openBugs(number, named(question.site)),
      link: { label: this.texts.links.bugs, href: address("/bugs", question.site) },
    };
  }

  private async caseCount(question: Question): Promise<Reply> {
    const pages = await this.pages(question);
    return {
      text: this.texts.caseCount(
        total(pages, "cases"),
        total(pages, "automated"),
        named(question.site),
      ),
      link: { label: this.texts.links.cases, href: address("/cases", question.site) },
    };
  }

  private async automation(question: Question): Promise<Reply> {
    const pages = await this.pages(question);
    const cases = total(pages, "cases");
    if (cases === 0) return { text: this.texts.noCases(named(question.site)) };
    const automated = total(pages, "automated");
    const share = Math.round((100 * automated) / cases);
    return {
      text: this.texts.automated(automated, cases, share, named(question.site)),
      link: { label: this.texts.links.cases, href: address("/cases", question.site) },
    };
  }

  private async worstPages(question: Question): Promise<Reply> {
    const worst = (await this.pages(question))
      .filter((page) => page.open_bugs > 0)
      .sort((one, other) => other.open_bugs - one.open_bugs)
      .slice(0, MOST_LISTED);
    if (worst.length === 0) return { text: this.texts.noOpenBugs(named(question.site)) };
    const lines = worst.map(({ site, page, open_bugs }) => {
      const name = words(page);
      return `- ${question.site ? name : this.texts.pageOfSite(name, nameOf(site))}: ${open_bugs}`;
    });
    return {
      text: [this.texts.worstPages, ...lines].join("\n"),
      link: { label: this.texts.links.bugs, href: address("/bugs", question.site) },
    };
  }

  private async runCount(question: Question): Promise<Reply> {
    const { total: number } = await this.runs(question);
    return {
      text: this.texts.runCount(number, named(question.site)),
      link: { label: this.texts.links.runs, href: address("/runs", question.site) },
    };
  }

  private async lastRun(question: Question): Promise<Reply> {
    const { items } = await this.runs(question);
    const run = items[0];
    if (!run) return { text: this.texts.noRuns(named(question.site)) };
    const failed = (run.counts.failed ?? 0) + (run.counts.broken ?? 0);
    return {
      text: this.texts.lastRun(
        target(run, this.language),
        resultCount(run),
        passTrend(run, items, this.language),
        failed,
      ),
      link: { label: this.texts.links.run, href: `/runs/${run.id}` },
    };
  }

  private async failures(question: Question): Promise<Reply> {
    const { items } = await this.runs(question);
    const [latest] = items;
    if (!latest) return { text: this.texts.noRuns(named(question.site)) };
    const run = await this.api.get<Run>(`/api/runs/${latest.id}`, question.signal);
    const failed = run.results.filter(({ status }) => status === "failed" || status === "broken");
    const link = { label: this.texts.links.run, href: `/runs/${run.id}` };
    if (failed.length === 0) {
      return { text: this.texts.noFailures(target(run, this.language)), link };
    }
    const listed = failed.slice(0, MOST_LISTED);
    const lines = listed.map(
      ({ test, case_id }) => `- ${testTitle(test)}${case_id ? ` (${case_id})` : ""}`,
    );
    const others = failed.length - listed.length;
    if (others > 0) lines.push(`- ${this.texts.andMore(others)}`);
    return {
      text: [this.texts.failures(target(run, this.language)), ...lines].join("\n"),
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
      return { text: this.texts.noRecord(id) };
    }
  }

  private async described(id: string, signal: AbortSignal): Promise<string> {
    if (id.startsWith("TC-")) {
      const path = `/api/cases/${id}`;
      const { content, linked_test } = await this.api.get<StoredRecord<CaseContent>>(path, signal);
      return this.texts.testCase(
        id,
        content.title,
        words(content.page).toLowerCase(),
        nameOf(content.site),
        Boolean(linked_test),
      );
    }
    const { content } = await this.api.get<StoredRecord<BugContent>>(`/api/bugs/${id}`, signal);
    return this.texts.bug(
      id,
      content.title,
      words(content.page).toLowerCase(),
      nameOf(content.site),
      valueText(content.status ?? "open", this.language.texts),
    );
  }
}

function total(pages: PageSummary[], field: "cases" | "automated" | "open_bugs"): number {
  return pages.reduce((sum, page) => sum + page[field], 0);
}

function named(site: SiteName | ""): string {
  return site && nameOf(site);
}

function address(path: string, site: SiteName | ""): string {
  return site ? `${path}?site=${site}` : path;
}
