import { Text } from "@astryxdesign/core/Text";
import { useState, type KeyboardEvent, type PointerEvent } from "react";

import { useSeen } from "../components/useSeen";
import { useLanguage } from "../language/Language";
import { MONTHS, type Estimate } from "./estimate";

const STEPS: Record<string, number> = { ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1 };

/** All hours over a year, by hand and automated. Pointing or the arrow keys read one month. */
export function BreakEvenChart({ estimate }: { estimate: Estimate }) {
  const { ref, isSeen } = useSeen<HTMLElement>();
  const { texts, format } = useLanguage();
  const { benefits } = texts.dashboard;
  const [month, setMonth] = useState(MONTHS);
  const { breakEven } = estimate;
  const top = Math.max(estimate.byHand(MONTHS), estimate.automated(MONTHS));
  const x = (at: number) => (100 * at) / MONTHS;
  const y = (value: number) => 100 - (100 * value) / top;
  const line = (value: (at: number) => number) =>
    `M0 ${y(value(0))} L100 ${y(value(MONTHS))}`;
  const byHand = estimate.byHand(month);
  const automated = estimate.automated(month);

  const point = (event: PointerEvent<HTMLElement>) => {
    const { left, width } = event.currentTarget.getBoundingClientRect();
    const at = Math.round((MONTHS * (event.clientX - left)) / width);
    setMonth(Math.min(MONTHS, Math.max(0, at)));
  };
  const press = (event: KeyboardEvent) => {
    const next = { Home: 0, End: MONTHS }[event.key] ?? month + (STEPS[event.key] ?? NaN);
    if (Number.isNaN(next)) return;
    event.preventDefault();
    setMonth(Math.min(MONTHS, Math.max(0, next)));
  };
  // Time runs from left to right in every language.
  return (
    <figure ref={ref} dir="ltr" className="break-even" data-seen={isSeen || undefined}>
      <figcaption>
        <Text weight="medium" hasTabularNumbers>
          {benefits.after(month)}
        </Text>
        <span className="legend">
          <span data-line="by-hand" aria-hidden="true" />
          <Text hasTabularNumbers>{benefits.byHandHours(format.hours(byHand))}</Text>
        </span>
        <span className="legend">
          <span data-line="automated" aria-hidden="true" />
          <Text hasTabularNumbers>{benefits.automatedHours(format.hours(automated))}</Text>
        </span>
      </figcaption>
      <div className="break-even-scale" aria-hidden="true">
        <Text color="secondary" hasTabularNumbers>
          {format.hours(top)}
        </Text>
        <Text color="secondary">0</Text>
      </div>
      <div
        className="break-even-plot"
        role="slider"
        tabIndex={0}
        aria-label={benefits.monthToRead}
        aria-valuemin={0}
        aria-valuemax={MONTHS}
        aria-valuenow={month}
        aria-valuetext={benefits.reading(month, format.hours(byHand), format.hours(automated))}
        onPointerMove={point}
        onPointerDown={point}
        onKeyDown={press}
      >
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
          {breakEven !== null && (
            <path
              data-area="saved"
              d={`M${x(breakEven)} ${y(estimate.byHand(breakEven))} L100 ${y(estimate.byHand(MONTHS))} V${y(estimate.automated(MONTHS))} Z`}
            />
          )}
          <path data-line="automated" d={line((at) => estimate.automated(at))} />
          <path data-line="by-hand" d={line((at) => estimate.byHand(at))} />
        </svg>
        <span className="break-even-month" style={{ insetInlineStart: `${x(month)}%` }} />
        <span
          className="break-even-dot"
          data-line="by-hand"
          style={{ insetInlineStart: `${x(month)}%`, insetBlockStart: `${y(byHand)}%` }}
        />
        <span
          className="break-even-dot"
          data-line="automated"
          style={{ insetInlineStart: `${x(month)}%`, insetBlockStart: `${y(automated)}%` }}
        />
        {breakEven !== null && (
          <span
            className="break-even-mark"
            data-late={x(breakEven) > 75 || undefined}
            data-low={y(estimate.byHand(breakEven)) > 85 || undefined}
            style={{
              insetInlineStart: `${x(breakEven)}%`,
              insetBlockStart: `${y(estimate.byHand(breakEven))}%`,
            }}
          >
            <span>{benefits.paidBack}</span>
          </span>
        )}
      </div>
      <div className="chart-ends break-even-ends" aria-hidden="true">
        <Text color="secondary">{benefits.start}</Text>
        <Text color="secondary">{texts.counts.months(MONTHS)}</Text>
      </div>
    </figure>
  );
}
