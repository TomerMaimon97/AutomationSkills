import type { Texts } from "../en";
import { counted } from "./common";

const tests = (number: number) => counted(number, "בדיקה אחת", "בדיקות");

export const runs: Texts["runs"] = {
  title: "ריצות בדיקה",
  intro: "מה קרה בכל פעם שהבדיקות האוטומטיות רצו.",
  all: "כל הריצות",
  environment: "סביבה",
  notLoaded: "אי אפשר היה לטעון את הריצות",
  oneNotLoaded: "אי אפשר היה לטעון את הריצה",
  counted: (number) => counted(number, "ריצה אחת", "ריצות"),
  nothingMatches: "לא נמצאו תוצאות",
  tryOther: "נסו פחות סינונים.",
  noneYet: "אין עדיין ריצות",
  appearHere: "הן יופיעו כאן אחרי שתוצאות של ריצה יועלו לאתר.",
  started: "התחלה",
  site: "אתר",
  results: "תוצאות",
  time: "משך",
  version: "גרסה",
  notRecorded: "לא נרשמה",
  withChanges: (commit) => `${commit} עם שינויים`,
  target: (site, environment) => `${site} ב-${environment}`,
  ended: {
    failed: (number) => counted(number, "אחת נכשלה", "נכשלו"),
    broken: (number) => counted(number, "אחת נשברה", "נשברו"),
    known_defect: (number) => counted(number, "באג ידוע אחד", "באגים ידועים"),
    skipped: (number) => counted(number, "אחת דולגה", "דולגו"),
    passed: (number) => counted(number, "אחת עברה", "עברו"),
  },
  passed: (rate) => `${rate}% עברו`,
  passedSame: (rate) => `${rate}% עברו, כמו בריצה הקודמת`,
  passedChanged: (rate, change) =>
    `${rate}% עברו, ${change > 0 ? "עלייה" : "ירידה"} של ${counted(Math.abs(change), "נקודה אחת", "נקודות")} מהריצה הקודמת`,
  passedOf: (passed, all) => `${passed} מתוך ${tests(all)} עברו`,
  showResults: "הצגת תוצאות",
  allResults: (number) => `הכול ${number}`,
  askAi: "שאלה ל-AI",
  askAiAbout: (test) => `שאלה ל-AI על ${test}`,
  chart: {
    title: "התוצאות לאורך זמן",
    intro: (most) =>
      `כל עמודה היא ריצה, והגובה שלה הוא מספר הבדיקות. בגבוהה ביותר: ${tests(most)}. בחרו תוצאה כדי להסתיר או להציג אותה.`,
    failedOrBroken: "נכשלה או נשברה",
    noResults: "אין תוצאות",
  },
};
