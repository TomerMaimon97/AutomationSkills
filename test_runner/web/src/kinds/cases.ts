import type { CaseContent } from "../api/client";
import { ENVIRONMENTS, options, PAGE_FIELD, SITES, type Kind } from "./kind";

const LEVELS = [
  { value: "api", label: "API" },
  { value: "contract", label: "Contract" },
  { value: "ui", label: "UI" },
  { value: "e2e", label: "End-to-end" },
  { value: "accessibility", label: "Accessibility" },
  { value: "load", label: "Load" },
];
const STATUSES = options("draft", "ready");

export const cases: Kind<CaseContent> = {
  path: "cases",
  one: "test case",
  many: "Test cases",
  intro: "What we check on each site, and whether a test does it for us.",
  create: "New case",
  empty: {
    title: "",
    site: "toolshop",
    page: "",
    level: "ui",
    priority: "medium",
    status: "draft",
    automation_plan: "none",
    environments: [],
    tags: [],
    requirements: [],
    description: "",
    preconditions: "",
    test_data: "",
    steps: [],
    archived: false,
  },
  fields: [
    { name: "title", label: "Title", type: "line", isRequired: true },
    { name: "site", label: "Site", type: "choice", options: SITES },
    PAGE_FIELD,
    { name: "level", label: "Level", type: "choice", options: LEVELS },
    { name: "priority", label: "Priority", type: "choice", options: options("low", "medium", "high") },
    { name: "status", label: "Status", type: "choice", options: STATUSES },
    {
      name: "automation_plan",
      label: "Automation plan",
      type: "choice",
      options: options("none", "planned", "not_worth_it"),
    },
    { name: "environments", label: "Environments", type: "choices", options: ENVIRONMENTS },
    { name: "tags", label: "Tags", type: "words", help: "Separate with commas, such as smoke, edge" },
    { name: "requirements", label: "Requirements", type: "words", help: "Such as HOME-01, HOME-02" },
    { name: "description", label: "Description", type: "text" },
    { name: "preconditions", label: "Preconditions", type: "text" },
    { name: "test_data", label: "Test data", type: "text" },
    { name: "steps", label: "Steps", type: "steps" },
  ],
  idWidth: 96,
  columns: [
    { name: "site", label: "Site", width: 112, filter: "site" },
    { name: "page", label: "Page", width: 112, filter: "page_name" },
    { name: "level", label: "Level", width: 120 },
    { name: "tags", label: "Tags", width: 240, filter: "tag" },
    { name: "automation", label: "Automation", width: 136 },
  ],
  filters: [
    { name: "level", label: "Level", options: LEVELS },
    { name: "automation", label: "Automation", options: options("automated", "not_automated") },
    { name: "status", label: "Status", options: STATUSES },
  ],
};
