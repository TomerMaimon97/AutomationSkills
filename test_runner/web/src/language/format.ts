import type { Texts } from "./en";

/** Writes numbers, dates and times as people of one language read them. */
export class Format {
  private readonly date: Intl.DateTimeFormat;

  constructor(
    private readonly locale: string,
    private readonly units: Texts["units"],
  ) {
    this.date = new Intl.DateTimeFormat(locale, { dateStyle: "medium", timeStyle: "short" });
  }

  number(value: number, digits = 0): string {
    return value.toLocaleString(this.locale, { maximumFractionDigits: digits });
  }

  /** A date with its time. */
  moment(time: string): string {
    return this.date.format(new Date(time));
  }

  duration(milliseconds: number): string {
    const seconds = milliseconds / 1000;
    if (seconds < 60) return this.units.seconds(seconds.toFixed(1));
    return this.units.minutesAndSeconds(Math.floor(seconds / 60), Math.round(seconds % 60));
  }

  milliseconds(value: number): string {
    return this.units.milliseconds(this.number(Math.round(value)));
  }

  /** Turn 1234.5 into "1,235 hours". Small numbers keep one decimal. */
  hours(value: number): string {
    return this.units.hours(this.number(value, Math.abs(value) < 10 ? 1 : 0));
  }
}
