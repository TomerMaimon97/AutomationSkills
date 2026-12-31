import type { BugContent } from "../api/client";
import { ENVIRONMENTS, PAGE_FIELD, SITES, type Kind } from "./kind";

const SEVERITIES = ["unrated", "low", "medium", "high", "critical"];
export const SOURCES = ["ui", "api", "database", "infrastructure", "unknown"];
const STATUSES = ["open", "in_progress", "fixed", "wont_fix"];

export const bugs: Kind<BugContent> = {
  path: "bugs",
  empty: {
    title: "",
    site: "toolshop",
    page: "",
    severity: "unrated",
    source: "unknown",
    status: "open",
    environments: [],
    test_cases: [],
    requirements: [],
    description: "",
    steps_to_reproduce: "",
    expected: "",
    actual: "",
    archived: false,
  },
  fields: [
    { name: "title", type: "line", isRequired: true },
    { name: "site", type: "choice", options: SITES },
    PAGE_FIELD,
    { name: "severity", type: "choice", options: SEVERITIES },
    { name: "source", type: "choice", options: SOURCES },
    { name: "status", type: "choice", options: STATUSES },
    { name: "environments", type: "choices", options: ENVIRONMENTS },
    { name: "test_cases", type: "words", help: "test_cases" },
    { name: "requirements", type: "words", help: "requirements" },
    { name: "description", type: "text" },
    { name: "steps_to_reproduce", type: "text" },
    { name: "expected", type: "text" },
    { name: "actual", type: "text" },
  ],
  idWidth: 192,
  columns: [
    { name: "site", width: 112, filter: "site" },
    { name: "page", width: 112, filter: "page_name" },
    { name: "source", width: 128 },
    { name: "severity", width: 112 },
    { name: "status", width: 112 },
    { name: "test_cases", width: 128 },
  ],
  filters: [
    { name: "source", options: SOURCES },
    { name: "severity", options: SEVERITIES },
    { name: "status", options: STATUSES },
  ],
};
