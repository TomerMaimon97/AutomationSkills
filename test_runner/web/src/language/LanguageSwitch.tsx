import { SegmentedControl, SegmentedControlItem } from "@astryxdesign/core/SegmentedControl";

import { useLanguage } from "./Language";
import { LANGUAGES, type LanguageId } from "./languages";

/** Chooses the language of the website. */
export function LanguageSwitch() {
  const { id, texts, choose } = useLanguage();
  return (
    <SegmentedControl
      label={texts.shell.language}
      size="sm"
      value={id}
      onChange={(value) => choose(value as LanguageId)}
    >
      {LANGUAGES.map(({ id: value, name, short, flag }) => (
        <SegmentedControlItem
          key={value}
          value={value}
          label={short}
          // The short name says too little to someone who hears it, so the flag gives the full one.
          icon={<img className="flag" src={flag} alt={name} width={20} height={14} />}
        />
      ))}
    </SegmentedControl>
  );
}
