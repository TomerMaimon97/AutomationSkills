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
import { useLanguage } from "../language/Language";
import { Section } from "./Section";

const PRINCIPLES = [
  {
    icon: GitFork,
    id: "inheritance",
    href: folder("src/pages/base"),
  },
  {
    icon: LockKeyhole,
    id: "encapsulation",
    href: folder("src/pages/saucedemo/login_page.py"),
  },
  {
    icon: Blocks,
    id: "composition",
    href: folder("src/components/checkout_page"),
  },
  {
    icon: Shapes,
    id: "abstraction",
    href: folder("utilities/types/response.py"),
  },
  {
    icon: FileCheck,
    id: "responsibility",
    href: folder("tests/unit/test_structure.py"),
  },
  {
    icon: Factory,
    id: "factory",
    href: folder("utilities/verifications/verify.py"),
  },
  {
    icon: SquareStack,
    id: "facade",
    href: folder("tests/fixtures/toolshop_manager.py"),
  },
  {
    icon: Plug,
    id: "adapter",
    href: folder("utilities/integrations"),
  },
] as const;

/** How the code is built, with a real file for each principle. */
export function CodeDesign() {
  const { code } = useLanguage().texts.dashboard;
  return (
    <Section
      id="code"
      title={code.title}
      text={code.text}
    >
      <Cards items={PRINCIPLES.map((one) => ({ ...one, ...code.principles[one.id] }))} />
      <Text as="p" color="secondary">
        {code.checked}
      </Text>
      <RepositoryFolders />
    </Section>
  );
}
