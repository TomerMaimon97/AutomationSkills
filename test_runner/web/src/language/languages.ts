import type { ProviderMessagesByLocale } from "@astryxdesign/core/i18n";

import { en, type Texts } from "./en";
import il from "./flags/il.svg";
import us from "./flags/us.svg";
import { Format } from "./format";

/** Everything that differs between two languages. */
export interface Language {
  id: LanguageId;
  /** As in the standard BCP 47, for dates and numbers. */
  locale: string;
  texts: Texts;
  format: Format;
  /** The texts inside the components of Astryx, which has its own English ones. */
  astryx: ProviderMessagesByLocale;
}

export type LanguageId = "en" | "he";

interface Choice {
  id: LanguageId;
  /** In the language itself, so that everyone finds their own. */
  name: string;
  short: string;
  flag: string;
  load: () => Promise<Language>;
}

/** The reports of the launcher are always in English, so they use this one directly. */
export const ENGLISH: Language = {
  id: "en",
  locale: "en-GB",
  texts: en,
  format: new Format("en-GB", en.units),
  astryx: {},
};

async function hebrew(): Promise<Language> {
  const [{ he }, { default: messages }] = await Promise.all([
    import("./he"),
    import("@astryxdesign/core/locales/he-IL.generated.js"),
  ]);
  const locale = "he-IL";
  const format = new Format(locale, he.units);
  return { id: "he", locale, texts: he, format, astryx: { [locale]: messages } };
}

/**
 * The languages of the website, in the order of the switch. For a new one, add its folder beside
 * `en` and an entry here. The build then lists every text that it still lacks.
 */
export const LANGUAGES: Choice[] = [
  { id: "en", name: "English", short: "EN", flag: us, load: () => Promise.resolve(ENGLISH) },
  { id: "he", name: "עברית", short: "עב", flag: il, load: hebrew },
];
