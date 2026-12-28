import type { BugContent } from "../api/client";
import { ENVIRONMENTS, options, PAGE_FIELD, SITES, type Kind } from "./kind";

const SEVERITIES = options("unrated", "low", "medium", "high", "critical");
const STATUSES = [
  ...options("open", "in_progress", "fixed"),
  { value: "wont_fix", label: "Won't fix" },
];

export const bugs: Kind<BugContent> = {
  path: "bugs",
  one: "bug",
  many: "Bugs",
  intro: "Real defects found while testing, and the test cases they affect.",
  create: "Report a bug",
  empty: {
    title: "",
    site: "toolshop",
    page: "",
    severity: "unrated",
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
    { name: "title", label: "Title", type: "line", isRequired: true },
    { name: "site", label: "Site", type: "choice", options: SITES },
    PAGE_FIELD,
    { name: "severity", label: "Severity", type: "choice", options: SEVERITIES },
    { name: "status", label: "Status", type: "choice", options: STATUSES },
    { name: "environments", label: "Environments", type: "choices", options: ENVIRONMENTS },
    { name: "test_cases", label: "Test cases", type: "words", help: "Such as TC-0001, TC-0002" },
    { name: "requirements", label: "Requirements", type: "words", help: "Such as HOME-01, HOME-02" },
    { name: "description", label: "Description", type: "text" },
    { name: "steps_to_reproduce", label: "Steps to reproduce", type: "text" },
    { name: "expected", label: "Expected result", type: "text" },
    { name: "actual", label: "Actual result", type: "text" },
  ],
  idWidth: 192,
  columns: [
    { name: "page", label: "Page", width: 112, filter: "page_name" },
    { name: "severity", label: "Severity", width: 112 },
    { name: "status", label: "Status", width: 112 },
    { name: "test_cases", label: "Test cases", width: 128 },
  ],
  filters: [
    { name: "site", label: "Site", options: SITES },
    { name: "severity", label: "Severity", options: SEVERITIES },
    { name: "status", label: "Status", options: STATUSES },
  ],
};
