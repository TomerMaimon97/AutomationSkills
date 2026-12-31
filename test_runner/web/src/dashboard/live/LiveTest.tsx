import { Icon } from "@astryxdesign/core/Icon";
import { IconButton } from "@astryxdesign/core/IconButton";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { Token } from "@astryxdesign/core/Token";
import { Bug, Check, Pause, Play, RotateCcw } from "lucide-react";

import { Filled } from "../../components/Filled";
import { useSeen } from "../../components/useSeen";
import { useSteps } from "../../components/useSteps";
import { useLanguage } from "../../language/Language";
import "./live.css";
import { Shop } from "./Shop";
import { BUG, CASE, STEPS, type LiveStep } from "./steps";

const TIMES = STEPS.map(({ time }) => time);

/** A test that uses a small shop by itself, and finds a bug that is really in the records. */
export function LiveTest() {
  const { ref, isVisible } = useSeen<HTMLElement>();
  const { index, isPlaying, isLast, show, play, pause } = useSteps({
    times: TIMES,
    isVisible,
    still: STEPS.length - 1,
  });
  const { texts } = useLanguage();
  const { live } = texts.dashboard;
  const [label, icon] = isPlaying
    ? [live.pause, Pause]
    : isLast
      ? [live.playAgain, RotateCcw]
      : [live.play, Play];
  return (
    <figure ref={ref} className="live-test" aria-label={live.name}>
      <div className="live-head">
        <Text weight="medium">{live.name}</Text>
        <Token size="sm" label={texts.common.demo} />
        <IconButton
          size="sm"
          variant="ghost"
          label={label}
          tooltip={label}
          icon={<Icon icon={icon} size="sm" />}
          onClick={() => (isPlaying ? pause() : play(isLast ? 0 : index))}
        />
      </div>
      <Shop step={STEPS[index] as LiveStep} />
      <ol className="live-steps">
        {STEPS.map(({ id, result }, number) => (
          <li key={id}>
            <button
              type="button"
              data-result={number <= index ? result : undefined}
              aria-current={number === index ? "step" : undefined}
              onClick={() => show(number)}
            >
              <span className="live-mark">
                {number <= index && <Icon icon={result === "failed" ? Bug : Check} size="sm" />}
              </span>
              {live.steps[id]}
            </button>
          </li>
        ))}
      </ol>
      <Text as="p" color="secondary">
        <Filled
          text={live.record}
          parts={{
            bug: (
              <Link href={`/bugs/${BUG}`} color="primary" weight="medium">
                <bdi>{BUG}</bdi>
              </Link>
            ),
            test: (
              <Link href={`/cases/${CASE}`} color="primary" weight="medium">
                <bdi>{CASE}</bdi>
              </Link>
            ),
          }}
        />
      </Text>
    </figure>
  );
}
