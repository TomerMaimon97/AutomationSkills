/** What the visitor can change about the estimate. */
export interface Assumptions {
  /** To check one case by hand. */
  minutes: number;
  /** How often every case is checked, each week. */
  runs: number;
  /** To write one automated test. */
  writing: number;
}

export const MONTHS = 12;
/** To keep one test working, each month. */
export const UPKEEP_MINUTES = 5;
export const USUAL: Assumptions = { minutes: 3, runs: 1, writing: 30 };

const WEEKS_PER_MONTH = 52 / 12;

/** The hours that a number of cases costs, checked by hand and by automated tests. */
export class Estimate {
  private readonly byHandMonthly: number;
  private readonly upkeepMonthly: number;
  private readonly writingOnce: number;

  constructor(cases: number, { minutes, runs, writing }: Assumptions) {
    this.byHandMonthly = (cases * minutes * runs * WEEKS_PER_MONTH) / 60;
    this.upkeepMonthly = (cases * UPKEEP_MINUTES) / 60;
    this.writingOnce = (cases * writing) / 60;
  }

  /** All hours until the end of a month. */
  byHand(month: number): number {
    return this.byHandMonthly * month;
  }

  automated(month: number): number {
    return this.writingOnce + this.upkeepMonthly * month;
  }

  saved(month: number): number {
    return this.byHand(month) - this.automated(month);
  }

  /** The month in which both cost the same, unless that is not within a year. */
  get breakEven(): number | null {
    const month = this.savedMonthly > 0 ? this.writingOnce / this.savedMonthly : Infinity;
    return month < MONTHS ? month : null;
  }

  /** Once the tests are written. */
  get savedMonthly(): number {
    return this.byHandMonthly - this.upkeepMonthly;
  }
}

/** Turn 1234.5 into "1,235 hours". Small numbers keep one decimal. */
export function hours(value: number): string {
  const digits = Math.abs(value) < 10 ? 1 : 0;
  const text = value.toLocaleString("en-GB", { maximumFractionDigits: digits });
  return `${text} ${text === "1" ? "hour" : "hours"}`;
}
