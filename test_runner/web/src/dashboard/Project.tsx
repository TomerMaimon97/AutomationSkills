import {
  Accessibility,
  AppWindow,
  Braces,
  Gauge,
  Route,
  ShieldAlert,
} from "lucide-react";

import { folder } from "../about/profile";
import { Cards } from "../components/Cards";
import { Section } from "./Section";

const KINDS = [
  {
    icon: AppWindow,
    name: "UI",
    text: "Search, filters, forms, cart and checkout, in a real browser.",
    href: folder("tests/ui"),
  },
  {
    icon: Braces,
    name: "API",
    text: "Data, roles, limits, and requests that must be refused.",
    href: folder("tests/api"),
  },
  {
    icon: Route,
    name: "End-to-end",
    text: "A new customer registers, buys a product and finds the invoice.",
    href: folder("tests/e2e"),
  },
  {
    icon: Accessibility,
    name: "Accessibility",
    text: "Scans with axe-core for severe problems.",
    href: folder("tests/accessibility"),
  },
  {
    icon: ShieldAlert,
    name: "Security",
    text: "Other people’s data, hostile input and closed pages.",
    href: folder("tests/cs"),
  },
  {
    icon: Gauge,
    name: "Load",
    text: "Many visitors searching at once, on a private copy.",
    href: folder("tests/stress"),
  },
];

/** What the tests of the project do. */
export function Project() {
  return (
    <Section
      id="project"
      title="What the project does"
      text="It tests two web shops, Toolshop and SauceDemo, and this website itself. Every test of a site belongs to a written test case. When a test finds a real bug, the bug gets a record with steps to repeat it, and the test keeps checking until it is fixed."
    >
      <Cards items={KINDS} />
    </Section>
  );
}
