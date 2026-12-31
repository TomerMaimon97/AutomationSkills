import { Text } from "@astryxdesign/core/Text";

import { folder } from "../about/profile";
import { RepositoryFolders } from "../components/RepositoryFolders";
import { useLanguage } from "../language/Language";
import { DesignStory } from "./design/DesignStory";
import { Section } from "./Section";

const PRINCIPLES = [
  {
    id: "inheritance",
    href: folder("src/pages/base"),
  },
  {
    id: "encapsulation",
    href: folder("src/pages/saucedemo/login_page.py"),
  },
  {
    id: "composition",
    href: folder("src/components/checkout_page"),
  },
  {
    id: "abstraction",
    href: folder("utilities/types/response.py"),
  },
  {
    id: "responsibility",
    href: folder("tests/unit/test_structure.py"),
  },
  {
    id: "factory",
    href: folder("utilities/verifications/verify.py"),
  },
  {
    id: "facade",
    href: folder("tests/fixtures/toolshop_manager.py"),
  },
  {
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
      <DesignStory items={PRINCIPLES} />
      <Text as="p" color="secondary">
        {code.checked}
      </Text>
      <RepositoryFolders />
    </Section>
  );
}
