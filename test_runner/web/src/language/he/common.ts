import type { Texts } from "../en";

/** Turn 1 into "באג אחד", which is given whole, and 2 with "באגים" into "2 באגים". */
export function counted(number: number, one: string, many: string): string {
  return number === 1 ? one : `${number} ${many}`;
}

/** Keeps a part that is read from left to right in its own order, such as "120 ms". */
export function leftToRight(text: string): string {
  return `\u2066${text}\u2069`;
}

export const actions: Texts["actions"] = {
  tryAgain: "ניסיון נוסף",
  clearFilters: "ניקוי הסינון",
  save: "שמירה",
  cancel: "ביטול",
  remove: "הסרה",
};

export const common: Texts["common"] = {
  all: "הכול",
  none: "אין",
  demo: "הדגמה",
  busy: "בפעולה",
  steps: "שלבים",
  usedHere: "בשימוש כאן",
  example: "דוגמה",
  sectionsOfThisPage: "חלקי העמוד",
  noCasesOnSite: "לאתר הזה אין עדיין מקרי בדיקה.",
  drawing: {
    controls: "גודל התצוגה",
    zoomIn: "הגדלה",
    zoomOut: "הקטנה",
    showAll: "הצגת הכול",
    line: (from, to) => `קו מ-${from} אל ${to}`,
  },
};

export const counts: Texts["counts"] = {
  bugs: (number) => counted(number, "באג אחד", "באגים"),
  cases: (number) => counted(number, "מקרה אחד", "מקרים"),
  testCases: (number) => counted(number, "מקרה בדיקה אחד", "מקרי בדיקה"),
  tests: (number) => counted(number, "בדיקה אחת", "בדיקות"),
  pages: (number) => counted(number, "עמוד אחד", "עמודים"),
  minutes: (number) => counted(number, "דקה אחת", "דקות"),
  months: (number) => counted(number, "חודש אחד", "חודשים"),
};

export const units: Texts["units"] = {
  seconds: (seconds) => `${seconds} שנ׳`,
  minutesAndSeconds: (minutes, seconds) => `${minutes} דק׳ ${seconds} שנ׳`,
  milliseconds: (milliseconds) => leftToRight(`${milliseconds} ms`),
  hours: (hours) => (hours === "1" ? "שעה אחת" : `${hours} שעות`),
};

export const values: Texts["values"] = {
  draft: "טיוטה",
  ready: "מוכן",
  low: "נמוכה",
  medium: "בינונית",
  high: "גבוהה",
  critical: "קריטית",
  unrated: "לא דורגה",
  none: "אין",
  planned: "מתוכננת",
  not_worth_it: "לא משתלמת",
  automated: "אוטומטי",
  not_automated: "לא אוטומטי",
  open: "פתוח",
  in_progress: "בטיפול",
  fixed: "תוקן",
  wont_fix: "לא יתוקן",
  api: "API",
  contract: "חוזה API",
  ui: "ממשק",
  e2e: "מקצה לקצה",
  accessibility: "נגישות",
  load: "עומס",
  database: "מסד נתונים",
  infrastructure: "תשתית",
  unknown: "לא ידוע",
  failed: "נכשלה",
  broken: "נשברה",
  known_defect: "באג ידוע",
  skipped: "דולגה",
  passed: "עברה",
  owner: "בעלי האתר",
  visitor: "מבקרי האתר",
  import: "ייבוא",
};

/** The sentences of `ServerMessage` in resources/messages.py. One that is missing stays in English. */
const server: Record<string, string> = {
  "There is nothing with this ID.": "אין דבר עם המזהה הזה.",
  "This was changed after you opened it. Reload it and try again.":
    "הפריט השתנה אחרי שפתחתם אותו. טענו אותו מחדש ונסו שוב.",
  "Only the owner of this site can do this.": "רק בעלי האתר יכולים לעשות זאת.",
  "Too many requests. Wait a minute and try again.": "יותר מדי בקשות. המתינו דקה ונסו שוב.",
  "This is too much data.": "יש כאן יותר מדי נתונים.",
  "Some of this data is not valid.": "חלק מהנתונים אינם תקינים.",
  "The database does not answer. Try again in a minute.": "מסד הנתונים אינו עונה. נסו שוב בעוד דקה.",
  "That was the last question for today. Saved answers still work.":
    "זו הייתה השאלה האחרונה להיום. תשובות שמורות עדיין זמינות.",
  "The assistant has no answer right now. Try again in a minute.":
    "אין כרגע תשובה. נסו שוב בעוד דקה.",
  "control characters are not allowed": "אי אפשר להשתמש בתווי בקרה",
  "the question does not say what it is about": "לא ברור מהשאלה במה היא עוסקת",
};

export const errors: Texts["errors"] = {
  server,
  offline: "אין גישה לשרת. בדקו את החיבור ונסו שוב.",
  serverProblem: "הייתה תקלה בשרת. נסו שוב בעוד דקה.",
  invalid: "חלק מהנתונים אינם תקינים.",
  conflict: "הפריט השתנה אחרי שפתחתם אותו. טענו אותו מחדש ונסו שוב.",
  notFound: "אין דבר עם המזהה הזה.",
  storage: "הדפדפן לא הצליח לשמור. האחסון שלו מלא או חסום לאתר הזה.",
  logo: "אי אפשר היה לטעון את הלוגו. נסו שוב.",
  report: "אי אפשר היה לטעון את הדוח של Allure. נסו שוב.",
  fields: {
    needed: "שדה חובה",
    tooLong: (most) => `עד ${most} תווים`,
    tooMany: (most) => `עד ${most} פריטים`,
    control: "אי אפשר להשתמש בתווי בקרה",
    page: "רק אותיות קטנות באנגלית, ספרות ומקפים, למשל home",
    tags: "רק אותיות קטנות באנגלית, ספרות ומקפים, למשל smoke",
    requirements: "מזהים כמו HOME-01",
    test_cases: "מזהים כמו TC-0001",
  },
};
