import type { Texts } from "../en";
import { counted } from "./common";

export const plans: Texts["plans"] = {
  title: "תוכניות בדיקה",
  intro: "מקרי בדיקה ששייכים יחד, וכמה מהם אוטומטיים.",
  menu: "תוכניות הבדיקה בעמוד",
  create: "תוכנית חדשה",
  notLoaded: "אי אפשר היה לטעון את תוכניות הבדיקה",
  onlyManual: "רק לא אוטומטיים",
  noneOnSite: "לאתר הזה אין עדיין תוכניות בדיקה.",
  automatedOf: (automated, all) => `${automated} מתוך ${all} אוטומטיים`,
  add: "הוספת מקרי בדיקה",
  addNumber: (number) => `הוספת ${counted(number, "מקרה בדיקה אחד", "מקרי בדיקה")}`,
  addTo: (plan) => `הוספת מקרי בדיקה אל ${plan}`,
  edit: (plan) => `עריכת ${plan}`,
  remove: (plan) => `הסרת ${plan}`,
  removeTitle: (plan) => `להסיר את ${plan}?`,
  removal:
    "התוכנית תיעלם רק בדפדפן הזה, ומקרי הבדיקה שלה יישארו. תוכנית שהוספתם בעצמכם תימחק לתמיד.",
  noCases: "אין מקרי בדיקה",
  allAutomated: "הכול אוטומטי",
  empty: "לתוכנית הזאת אין כאן עדיין מקרי בדיקה. בחרו ״הוספת מקרי בדיקה״.",
  nothingManual: "כל המקרים בתוכנית הזאת אוטומטיים.",
  cases: "מקרי בדיקה",
  testCase: "מקרה בדיקה",
  siteAndPage: "אתר ועמוד",
  name: "שם",
  goal: "מטרה",
  goalHelp: "מה התוכנית מוכיחה, או מתי להריץ אותה",
  chooseCases: "בחירת מקרי בדיקה",
};
