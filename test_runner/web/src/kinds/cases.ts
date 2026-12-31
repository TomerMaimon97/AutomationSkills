import type { CaseContent } from "../api/client";
import { ENVIRONMENTS, PAGE_FIELD, SITES, type Kind } from "./kind";

const LEVELS = ["api", "contract", "ui", "e2e", "accessibility", "load"];
const STATUSES = ["draft", "ready"];

export const cases: Kind<CaseContent> = {
  path: "cases",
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
    { name: "title", type: "line", isRequired: true },
    { name: "site", type: "choice", options: SITES },
    PAGE_FIELD,
    { name: "level", type: "choice", options: LEVELS },
    { name: "priority", type: "choice", options: ["low", "medium", "high"] },
    { name: "status", type: "choice", options: STATUSES },
    {
      name: "automation_plan",
      type: "choice",
      options: ["none", "planned", "not_worth_it"],
    },
    { name: "environments", type: "choices", options: ENVIRONMENTS },
    { name: "tags", type: "words", help: "tags" },
    { name: "requirements", type: "words", help: "requirements" },
    { name: "description", type: "text" },
    { name: "preconditions", type: "text" },
    { name: "test_data", type: "text" },
    { name: "steps", type: "steps" },
  ],
  idWidth: 96,
  columns: [
    { name: "site", width: 112, filter: "site" },
    { name: "page", width: 112, filter: "page_name" },
    { name: "level", width: 120 },
    { name: "tags", width: 240, filter: "tag" },
    { name: "automation", width: 136 },
  ],
  filters: [
    { name: "level", options: LEVELS },
    { name: "automation", options: ["automated", "not_automated"] },
    { name: "status", options: STATUSES },
  ],
};
