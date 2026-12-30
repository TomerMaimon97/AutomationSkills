import type { AssistantQuestion, SiteName } from "../api/client";
import { label as nameOf } from "../components/Value";
import { SITES } from "../kinds/kind";

/** One test of a run, which the visitor asks about. */
export interface Failure {
  runId: number;
  /** The place of the test in the run, counted from 1. */
  result: number;
  title: string;
}

interface Topic {
  topic: AssistantQuestion["topic"];
  label: string;
}

const ABOUT_A_RUN: Topic[] = [
  { topic: "run_summary", label: "Summarise this run" },
  { topic: "run_priorities", label: "Which failures matter most?" },
  { topic: "run_changes", label: "What changed since the last run?" },
];
const ABOUT_A_FAILURE: Topic[] = [
  { topic: "failure_cause", label: "Why did this fail?" },
  { topic: "failure_known", label: "Is this a known bug?" },
];
const ABOUT_THE_SITE: Topic[] = [
  { topic: "question", label: "What needs attention first?" },
  { topic: "question", label: "Which pages need more tests?" },
];

/** What the page shows, in the form that the server expects. */
export function subject(
  pathname: string,
  failure: Failure | null,
): Omit<AssistantQuestion, "topic"> {
  const text = "";
  if (failure) return { text, run_id: failure.runId, result: failure.result };
  const [, kind, id] = pathname.split("/");
  if (kind === "runs" && Number(id)) return { text, run_id: Number(id) };
  if ((kind === "cases" || kind === "bugs") && id && id !== "new") return { text, record_id: id };
  return { text };
}

/** The ready questions that fit the page, with what each sends to the server. */
export function readyQuestions(
  about: Omit<AssistantQuestion, "topic">,
  site: SiteName | "",
): { label: string; question: AssistantQuestion }[] {
  const topics = about.result
    ? ABOUT_A_FAILURE
    : about.run_id
      ? ABOUT_A_RUN
      : about.record_id
        ? []
        : ABOUT_THE_SITE;
  // The server's own topics have their own text. Other questions name the chosen site.
  return topics.map(({ topic, label }) => {
    const named = site ? `${label} Only about ${nameOf(site, SITES)}.` : label;
    return { label, question: { ...about, topic, text: topic === "question" ? named : "" } };
  });
}
