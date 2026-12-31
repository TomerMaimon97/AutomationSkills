import type { Texts } from "../en";

export const shell: Texts["shell"] = {
  dashboard: "לוח בקרה",
  about: "אודות",
  cases: "מקרי בדיקה",
  plans: "תוכניות בדיקה",
  bugs: "באגים",
  runs: "ריצות",
  map: "מפה",
  launcher: "הפעלה",
  integrations: "חיבורים",
  website: "אתר",
  allSites: "כל האתרים",
  language: "שפה",
  useLight: "מעבר לצבעים בהירים",
  useDark: "מעבר לצבעים כהים",
  notFound: {
    title: "אין עמוד כזה",
    text: "אולי נפלה טעות בכתובת, או שהעמוד עבר למקום אחר.",
    openCases: "פתיחת מקרי הבדיקה",
  },
  mapPage: {
    intro: "האתרים שהבדיקות שלי בודקות והעמודים שלהם. גררו כדי לזוז, ופתחו עמוד כדי לראות את מקרי הבדיקה שלו.",
    notLoaded: "אי אפשר היה לטעון את המפה",
    automated: (share) => `${share}% אוטומטיים`,
  },
};
