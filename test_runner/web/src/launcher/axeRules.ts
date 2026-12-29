export type Impact = "critical" | "serious" | "unknown";

/** What a rule of axe checks, in words for people who do not know the rule. */
export interface AxeRule {
  id: string;
  impact: Impact;
  title: string;
  affects: string;
  fix: string;
  /** The success criterion of WCAG 2.2, and its page in the explanation by the W3C. */
  criterion: string;
  page: string;
}

const UNDERSTANDING = "https://www.w3.org/WAI/WCAG22/Understanding/";

const NAME = { criterion: "4.1.2 Name, Role, Value (A)", page: "name-role-value" };
const STRUCTURE = {
  criterion: "1.3.1 Info and Relationships (A)",
  page: "info-and-relationships",
};

/** Impacts and criteria are those of axe-core 4.14, which our tests use. */
const RULES: AxeRule[] = [
  {
    id: "aria-required-children",
    impact: "critical",
    title: "A group lacks the parts that its role promises",
    affects: "Screen reader users hear a list of tabs or options that seems empty.",
    fix: "Give the elements inside it the roles that belong to it, such as tab in a tablist.",
    ...STRUCTURE,
  },
  {
    id: "aria-required-parent",
    impact: "critical",
    title: "A part stands outside the group that its role needs",
    affects: "Screen reader users do not hear how many tabs or options there are, or which one is open.",
    fix: "Place the element directly in the group that its role belongs to.",
    ...STRUCTURE,
  },
  {
    id: "button-name",
    impact: "critical",
    title: "A button has no name",
    affects: "Screen reader users hear only “button”, and voice control cannot press it.",
    fix: "Add text to the button, or an aria-label when it shows only an icon.",
    ...NAME,
  },
  {
    id: "image-alt",
    impact: "critical",
    title: "An image has no text alternative",
    affects: "People who cannot see the image do not learn what it shows.",
    fix: "Describe the image in its alt text, or leave the alt text empty when it is decoration.",
    criterion: "1.1.1 Non-text Content (A)",
    page: "non-text-content",
  },
  {
    id: "label",
    impact: "critical",
    title: "A form field has no label",
    affects: "Screen reader users do not know what to type.",
    fix: "Connect a visible label to the field.",
    ...NAME,
  },
  {
    id: "select-name",
    impact: "critical",
    title: "A list of choices has no label",
    affects: "Screen reader users do not know what they choose.",
    fix: "Connect a visible label to the list.",
    ...NAME,
  },
  {
    id: "color-contrast",
    impact: "serious",
    title: "Text stands out too little from its background",
    affects: "People with low vision, and everyone in bright light, cannot read it well.",
    fix: "Use a contrast of at least 4.5 to 1, or 3 to 1 for large text.",
    criterion: "1.4.3 Contrast (Minimum) (AA)",
    page: "contrast-minimum",
  },
  {
    id: "document-title",
    impact: "serious",
    title: "The page has no title",
    affects: "Screen reader users cannot tell which page is open.",
    fix: "Give every page a title that names it.",
    criterion: "2.4.2 Page Titled (A)",
    page: "page-titled",
  },
  {
    id: "html-has-lang",
    impact: "serious",
    title: "The page does not name its language",
    affects: "A screen reader may read the text with the wrong pronunciation.",
    fix: "Set the lang attribute of the page.",
    criterion: "3.1.1 Language of Page (A)",
    page: "language-of-page",
  },
  {
    id: "label-content-name-mismatch",
    impact: "serious",
    title: "The name of a control lacks the text that it shows",
    affects: "Voice control users say the text they see, and nothing happens.",
    fix: "Begin the accessible name with the visible text.",
    criterion: "2.5.3 Label in Name (A)",
    page: "label-in-name",
  },
  {
    id: "link-name",
    impact: "serious",
    title: "A link has no name",
    affects: "Screen reader users hear a link without learning where it leads.",
    fix: "Add text to the link, or an aria-label when it shows only an icon.",
    criterion: "2.4.4 Link Purpose (In Context) (A)",
    page: "link-purpose-in-context",
  },
  {
    id: "list",
    impact: "serious",
    title: "A list holds something other than list items",
    affects: "Screen readers may announce the wrong number of items, or no list at all.",
    fix: "Put only list items directly in the list, and everything else inside them.",
    ...STRUCTURE,
  },
  {
    id: "listitem",
    impact: "serious",
    title: "A list item stands outside a list",
    affects: "Screen reader users do not hear that the items belong together.",
    fix: "Place the item directly in a list.",
    ...STRUCTURE,
  },
  {
    id: "target-size",
    impact: "serious",
    title: "A target is too small or too close to another",
    affects: "People with a tremor or large fingers press the wrong one.",
    fix: "Make it at least 24 by 24 pixels, or leave that much room around it.",
    criterion: "2.5.8 Target Size (Minimum) (AA)",
    page: "target-size-minimum",
  },
];

const BY_ID = new Map(RULES.map((rule) => [rule.id, { ...rule, page: UNDERSTANDING + rule.page }]));

/** A rule by its name. A scan may break one that is not described here, and it still counts. */
export function axeRule(id: string): AxeRule {
  return (
    BY_ID.get(id) ?? {
      id,
      impact: "unknown",
      title: id,
      affects: "This rule is not described here yet.",
      fix: "See the explanation of the rule by axe.",
      criterion: "",
      page: "",
    }
  );
}

/** The rules that a text names after "axe rule:" or "axe rules:". */
export function namedRules(text: string): AxeRule[] {
  const sentence = /axe rules?:([^.]*)/i.exec(text)?.[1] ?? "";
  // Only whole names count: "on the label of the button" does not name the rule "label".
  const names = new Set(sentence.split(/,|\sand\s/).map((name) => name.trim()));
  return [...names].flatMap((name) => BY_ID.get(name) ?? []);
}
