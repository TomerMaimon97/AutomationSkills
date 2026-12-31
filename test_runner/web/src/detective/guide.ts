import { matchPath } from "react-router";

import type { Texts } from "../language/en";

type GuideId = keyof Texts["detective"]["guides"];

/** What the detective says about one kind of page. */
export interface Guide {
  id: GuideId;
  paths: string[];
  name: string;
  /** What the page is, and how to use it. */
  text: string;
  /** Ready questions for the bot, which must know the answers. */
  questions: string[];
}

/** The first match counts, so a form comes before the page of one record. */
const PATHS: [GuideId, string[]][] = [
  ["dashboard", ["/"]],
  ["case-form", ["/cases/new", "/cases/:id/edit"]],
  ["bug-form", ["/bugs/new", "/bugs/:id/edit"]],
  ["case", ["/cases/:id"]],
  ["bug", ["/bugs/:id"]],
  ["cases", ["/cases"]],
  ["bugs", ["/bugs"]],
  ["plans", ["/plans"]],
  ["run", ["/runs/:id"]],
  ["runs", ["/runs"]],
  ["map", ["/map"]],
  ["launcher", ["/launcher"]],
  ["integrations", ["/integrations"]],
  ["about", ["/about"]],
];

function guide(id: GuideId, paths: string[], { detective }: Texts): Guide {
  return { id, paths, ...detective.guides[id] };
}

export function guideFor(pathname: string, texts: Texts): Guide {
  const [id, paths] = PATHS.find(([, known]) =>
    known.some((path) => matchPath(path, pathname)),
  ) ?? ["lost", []];
  return guide(id, paths, texts);
}

/** The page that a question names, such as "What is the launcher for?". */
export function guideNamedIn(question: string, texts: Texts): Guide | undefined {
  return PATHS.filter(([, paths]) => !paths.some((path) => path.includes(":")))
    .map(([id, paths]) => guide(id, paths, texts))
    .find(({ name }) => question.includes(name.toLowerCase()));
}
