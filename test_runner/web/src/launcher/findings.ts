import { words } from "../kinds/kind";
import { axeRule, namedRules, type AxeRule, type Impact } from "./axeRules";
import type { FinishedLaunch } from "./finished";
import { affects, folder, type Bug, type LaunchResult } from "./launch";

export const IMPACTS: Impact[] = ["critical", "serious", "unknown"];

/** One broken rule. The same bug on several pages is one problem. */
export interface Problem {
  rule: AxeRule;
  /** Missing when nobody has reported the problem yet. */
  bug?: Bug;
  pages: Set<string>;
  elements: Set<string>;
}

export interface Findings {
  scans: LaunchResult[];
  /** Worst first, and new ones before known ones. */
  problems: Problem[];
  /** Scans that failed for another reason, such as a page that did not open. */
  unexplained: LaunchResult[];
}

/** The page of a scan, as people read it. */
export function pageOf(result: LaunchResult): string {
  return words(result.record.content.page);
}

export function hasScans({ slots }: FinishedLaunch): boolean {
  return slots.some(({ result }) => isScan(result));
}

function isScan({ record, status }: LaunchResult): boolean {
  return folder(record) === "accessibility" && status !== "skipped";
}

/** The problems as our tests print them, such as `Violation(rule='list', element='ul')`. */
function violations(text: string): { rule: string; element: string }[] {
  const printed =
    /Violation\(rule='([\w-]+)', element=(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)")\)/g;
  return [...text.matchAll(printed)].map(([, rule = "", single, double]) => ({
    rule,
    element: (single ?? double ?? "").replace(/\\(.)/g, "$1"),
  }));
}

/** What a failed scan found beyond what its test expected. */
function unexpected(message: string): { rule: string; element: string }[] {
  const expectation = /expected \[.*?\], got (?=\[)/gs;
  const expected = violations((message.match(expectation) ?? []).join(" "));
  return violations(message.replace(expectation, "")).filter(
    ({ rule, element }) =>
      !expected.some((known) => known.rule === rule && known.element === element),
  );
}

/**
 * What the scans of a launch found. A scan that passes can still have known problems, because
 * its test accepts those that are reported as bugs.
 */
export function findings({ slots, bugs, settings }: FinishedLaunch): Findings {
  const scans = slots.map(({ result }) => result).filter(isScan);
  const problems = new Map<string, Problem>();
  const unexplained: LaunchResult[] = [];
  const add = (rule: AxeRule, page: string, bug?: Bug, element?: string) => {
    const key = `${rule.id} ${bug?.id ?? ""}`;
    const problem = problems.get(key) ?? { rule, bug, pages: new Set(), elements: new Set() };
    problem.pages.add(page);
    if (element) problem.elements.add(element);
    problems.set(key, problem);
  };
  for (const scan of scans) {
    const page = pageOf(scan);
    const known = bugs
      .filter((bug) => bug.id === scan.bug_id || affects(bug, scan.record, settings.environment))
      .map((bug) => ({ bug, rules: namedRules(bug.content.description ?? "") }));
    for (const { bug, rules } of known) for (const rule of rules) add(rule, page, bug);

    const hasFailed = scan.status === "failed" || scan.status === "broken";
    const found = hasFailed ? unexpected(scan.message ?? "") : [];
    for (const { rule, element } of found) add(axeRule(rule), page, undefined, element);

    const isKnown = known.some(({ bug, rules }) => bug.id === scan.bug_id && rules.length > 0);
    if (hasFailed ? found.length === 0 : scan.status === "known_defect" && !isKnown) {
      unexplained.push(scan);
    }
  }
  const order = ({ rule, bug }: Problem) => IMPACTS.indexOf(rule.impact) * 2 + (bug ? 1 : 0);
  return {
    scans,
    problems: [...problems.values()].sort((one, other) => order(one) - order(other)),
    unexplained,
  };
}
