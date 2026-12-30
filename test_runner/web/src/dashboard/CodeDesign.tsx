import { Text } from "@astryxdesign/core/Text";
import {
  Blocks,
  Factory,
  FileCheck,
  GitFork,
  LockKeyhole,
  Plug,
  Shapes,
  SquareStack,
} from "lucide-react";

import { folder } from "../about/profile";
import { Cards } from "../components/Cards";
import { RepositoryFolders } from "../components/RepositoryFolders";
import { Section } from "./Section";

const PRINCIPLES = [
  {
    icon: GitFork,
    name: "Inheritance",
    text: "Every page builds on one base page. Cases and bugs share one more, so what they have in common is written once.",
    href: folder("src/pages/base"),
  },
  {
    icon: LockKeyhole,
    name: "Encapsulation",
    text: "A test calls “sign in”. Only the login page knows its fields and buttons, so a redesign changes one file.",
    href: folder("src/pages/saucedemo/login_page.py"),
  },
  {
    icon: Blocks,
    name: "Composition",
    text: "The checkout page is put together from four steps, and each is a class of its own.",
    href: folder("src/components/checkout_page"),
  },
  {
    icon: Shapes,
    name: "Abstraction",
    text: "Checks need only something that acts like an answer, not a certain tool.",
    href: folder("utilities/types/response.py"),
  },
  {
    icon: FileCheck,
    name: "Single responsibility",
    text: "One class per file, with one job. A unit test fails when a file holds more.",
    href: folder("tests/unit/test_structure.py"),
  },
  {
    icon: Factory,
    name: "Factory",
    text: "One class, Verify, builds the right check for a page, an answer or a value.",
    href: folder("utilities/verifications/verify.py"),
  },
  {
    icon: SquareStack,
    name: "Facade",
    text: "One manager per site gives a test everything it needs, and sets up each part only when used.",
    href: folder("tests/fixtures/toolshop_manager.py"),
  },
  {
    icon: Plug,
    name: "Adapter",
    text: "Playwright, Locust and other tools sit behind our own classes, so one can be replaced in one place.",
    href: folder("utilities/integrations"),
  },
];

/** How the code is built, with a real file for each principle. */
export function CodeDesign() {
  return (
    <Section
      id="code"
      title="How the code is designed"
      text="The project is object-oriented and follows the Page Object Model: a test says what to check, and classes know how. Each card opens the code that shows it."
    >
      <Cards items={PRINCIPLES} />
      <Text as="p" color="secondary">
        Checked before every commit: strict types with mypy, code rules with Ruff, the size of files
        and functions, and a scan for secrets.
      </Text>
      <RepositoryFolders />
    </Section>
  );
}
