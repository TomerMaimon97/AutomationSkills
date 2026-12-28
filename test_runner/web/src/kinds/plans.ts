import type { CaseContent } from "../api/client";

export interface Plan {
  id: string;
  name: string;
  goal: string;
  /** Chooses the cases, so that a new case joins its plans by itself. */
  includes: (content: CaseContent) => boolean;
}

const onPages =
  (...pages: string[]) =>
  ({ site, page }: CaseContent) =>
    site !== "test_runner" && pages.includes(page);

const tagged = (tag: string) => (content: CaseContent) => (content.tags ?? []).includes(tag);

/** A case can be part of several plans. */
export const PLANS: Plan[] = [
  {
    id: "smoke",
    name: "Smoke",
    goal: "The main paths work. Run after every deployment.",
    includes: tagged("smoke"),
  },
  {
    id: "browse",
    name: "Find a product",
    goal: "Customers can search, filter and open what the shop sells.",
    includes: onPages("home", "category", "product", "rentals", "inventory"),
  },
  {
    id: "buy",
    name: "Cart and checkout",
    goal: "Customers can buy what is in their cart, once and for the right price.",
    includes: onPages("cart", "checkout"),
  },
  {
    id: "accounts",
    name: "Accounts and contact",
    goal: "People can register, log in, manage their account and send a message.",
    includes: onPages("register", "login", "account", "contact"),
  },
  {
    id: "security",
    name: "Security",
    goal: "Access, hostile input and private data are handled safely.",
    includes: tagged("security"),
  },
  {
    id: "accessibility",
    name: "Accessibility",
    goal: "The pages work with a keyboard and a screen reader.",
    includes: ({ level, tags }) =>
      level === "accessibility" || (tags ?? []).includes("accessibility"),
  },
  {
    id: "admin",
    name: "Shop administration",
    goal: "Staff can manage products, orders and customers. Planned, and not automated yet.",
    includes: onPages("admin"),
  },
  {
    id: "test-runner",
    name: "Test Runner website",
    goal: "This website shows its records correctly and protects them.",
    includes: ({ site }) => site === "test_runner",
  },
];
