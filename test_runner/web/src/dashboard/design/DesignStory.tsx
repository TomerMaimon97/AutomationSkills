import { useMediaQuery } from "@astryxdesign/core/hooks";
import { Heading } from "@astryxdesign/core/Heading";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";

import { LESS_MOTION } from "../../components/useSteps";
import { useLanguage } from "../../language/Language";
import "./design.css";
import { Drawing } from "./Drawing";
import type { PrincipleId } from "./shapes";
import { useReached } from "./useReached";

/** Room for the drawing beside the text. On a narrower screen each step has a drawing of its own. */
const WIDE = "(min-width: 60rem)";

/** The principles one after another, beside a drawing that takes the shape of the current one. */
export function DesignStory({ items }: { items: readonly { id: PrincipleId; href: string }[] }) {
  const { code } = useLanguage().texts.dashboard;
  const isWide = useMediaQuery(WIDE);
  const { ref, reached } = useReached<HTMLOListElement>();
  const current = items[reached] ?? items[0];
  const goTo = (number: number) => {
    const isStill = window.matchMedia(LESS_MOTION).matches;
    ref.current?.children[number]?.scrollIntoView({
      behavior: isStill ? "auto" : "smooth",
      block: "center",
    });
  };
  return (
    <div className="design">
      <ol ref={ref} className="design-steps">
        {items.map(({ id, href }, number) => (
          <li key={id} data-current={(isWide && number === reached) || undefined}>
            <Heading level={3}>
              <Link color="primary" href={href}>
                {code.principles[id].name}
              </Link>
            </Heading>
            <Text as="p" color="secondary">
              {code.principles[id].text}
            </Text>
            {!isWide && <Drawing of={id} />}
          </li>
        ))}
      </ol>
      {isWide && current && (
        <div className="design-view">
          <Drawing of={current.id} />
          <ol className="dots" aria-label={code.principlesLabel}>
            {items.map(({ id }, number) => (
              <li key={id}>
                <button
                  type="button"
                  aria-label={code.principles[id].name}
                  aria-current={number === reached ? "step" : undefined}
                  data-past={number < reached || undefined}
                  onClick={() => goTo(number)}
                />
              </li>
            ))}
          </ol>
        </div>
      )}
    </div>
  );
}
