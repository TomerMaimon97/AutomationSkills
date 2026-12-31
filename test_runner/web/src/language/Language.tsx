import { getLocaleDirection, InternationalizationProvider } from "@astryxdesign/core/i18n";
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";

import { ENGLISH, LANGUAGES, type Language, type LanguageId } from "./languages";

const KEY = "language";
/** Milliseconds that a page gets for itself before the other languages are fetched. */
const HEAD_START = 300;

interface ChosenLanguage extends Language {
  choose: (id: LanguageId) => void;
}

const LanguageContext = createContext<ChosenLanguage>({ ...ENGLISH, choose: () => {} });

function keep(id: LanguageId) {
  try {
    localStorage.setItem(KEY, id);
  } catch {
    // The choice then lasts until the page is closed.
  }
}

/** The languages that are here already, so that the switch shows them at once. */
const ready = new Map<string, Language>([[ENGLISH.id, ENGLISH]]);

async function fetchLanguage(id: string): Promise<Language> {
  const known = ready.get(id) ?? (await LANGUAGES.find((one) => one.id === id)?.load());
  if (!known) return ENGLISH;
  ready.set(id, known);
  return known;
}

/** Fetches the texts and letters of the other languages before anyone asks for them. */
function fetchAhead() {
  for (const { id, name } of LANGUAGES) {
    // Without a connection, choosing the language tries once more.
    fetchLanguage(id).catch(() => undefined);
    const font = getComputedStyle(document.body).fontFamily;
    document.fonts.load(`1rem ${font}`, name).catch(() => undefined);
  }
}

/** The language chosen in this browser before. The first visit is in English. */
export async function rememberedLanguage(): Promise<Language> {
  try {
    return await fetchLanguage(localStorage.getItem(KEY) ?? ENGLISH.id);
  } catch {
    return ENGLISH; // The browser blocks storage, or the texts could not be loaded.
  }
}

/** Shows the website in one language, and in the direction that it is read. */
export function LanguageProvider(props: { initial: Language; children: ReactNode }) {
  const { initial, children } = props;
  const [language, setLanguage] = useState(initial);
  const latest = useRef<LanguageId>(initial.id);
  const { locale } = language;
  useLayoutEffect(() => {
    document.documentElement.lang = locale;
    document.documentElement.dir = getLocaleDirection(locale);
  }, [locale]);

  useEffect(() => {
    const timer = setTimeout(fetchAhead, HEAD_START);
    return () => clearTimeout(timer);
  }, []);

  const choose = useCallback((id: LanguageId) => {
    latest.current = id;
    const show = (next: Language) => {
      // A slow language must not replace one that was chosen after it.
      if (latest.current !== id) return;
      keep(id);
      setLanguage(next);
    };
    const known = ready.get(id);
    if (known) show(known);
    // Without a connection the website stays in the language that it has.
    else fetchLanguage(id).then(show, () => undefined);
  }, []);
  const value = useMemo(() => ({ ...language, choose }), [language, choose]);
  return (
    <LanguageContext value={value}>
      <InternationalizationProvider locale={locale} messages={language.astryx}>
        {children}
      </InternationalizationProvider>
    </LanguageContext>
  );
}

/** The texts of the website, and how to write numbers and dates, in the chosen language. */
export function useLanguage(): ChosenLanguage {
  return useContext(LanguageContext);
}
