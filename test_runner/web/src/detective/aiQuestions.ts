import type { AssistantQuestion, SiteName } from "../api/client";
import { nameOf } from "../kinds/kind";
import { ENGLISH, type Language } from "../language/languages";

/** One test of a run, which the visitor asks about. */
export interface Failure {
  runId: number;
  /** The place of the test in the run, counted from 1. */
  result: number;
  title: string;
}

const ABOUT_A_RUN = ["run_summary", "run_priorities", "run_changes"] as const;
const ABOUT_A_FAILURE = ["failure_cause", "failure_known"] as const;
const ABOUT_THE_SITE = ["attention", "gaps"] as const;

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
  { id, texts }: Language,
): { label: string; question: AssistantQuestion }[] {
  const { aiQuestions } = texts.detective;
  const topics = about.result
    ? ABOUT_A_FAILURE
    : about.run_id
      ? ABOUT_A_RUN
      : about.record_id
        ? []
        : ABOUT_THE_SITE;
  return topics.map((name) => {
    const label = aiQuestions[name];
    if (name === "attention" || name === "gaps") {
      const text = site ? aiQuestions.onlyAbout(label, nameOf(site)) : label;
      return { label, question: { ...about, topic: "question", text } };
    }
    // The server has these questions in English, and the AI answers in the language of a question.
    return id === ENGLISH.id
      ? { label, question: { ...about, topic: name, text: "" } }
      : { label, question: { ...about, topic: "question", text: label } };
  });
}
