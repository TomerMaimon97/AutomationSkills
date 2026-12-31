import type { Texts } from "../en";
import { counted, leftToRight } from "./common";

export const about: Texts["about"] = {
  cv: "/tomer-maimon-cv-he.pdf",
  downloadCv: "הורדת קורות חיים",
  sections: {
    profile: "פרופיל",
    skills: "כישורים",
    experience: "ניסיון",
    background: "רקע",
  },
  name: "תומר מימון",
  title: "הנדסת QA, אוטומציה ותשתיות בדיקה",
  intro:
    "התחום שלי הוא QA ואוטומציית בדיקות. בניתי תשתיות בדיקה מאפס, האצתי ושיפרתי תשתיות קיימות, ושילבתי סוכני AI בעבודת ה-QA היומיומית, במערכות ווב, מובייל, קול ובלוקצ׳יין.",
  email: "אימייל",
  figures: {
    tests: { name: "בדיקות אוטומטיות שכתבתי", value: leftToRight("1,000+"), note: "בכל מקומות העבודה" },
    since: { name: "ב-QA ובאוטומציית בדיקות", value: "מ-2023", note: "מהתשתית הראשונה ועד סוכני AI" },
    companies: { name: "חברות", value: "3", note: "מ-10 ועד יותר מ-1000 עובדים" },
    systems: { name: "סוגי מערכות שבדקתי", value: "4", note: "ווב, מובייל, קול ובלוקצ׳יין" },
  },
  achievements: {
    agents: "בניתי סוכני AI שמכירים את מאגר הקוד, ומאיצים חקירת באגים וכתיבת בדיקות אוטומטיות.",
    agentTools:
      "חיברתי את הסוכנים ל-Jira, ‏ReportPortal, ‏Gerrit ו-Playwright, והעשרתי אותם במאגר הקוד ובמסמכי הדרישות. החקירה השתפרה, וצריכת הטוקנים ירדה בעד 95%.",
    voice:
      "פיתחתי תהליכי אוטומציה וחקירה למערכות קול ו-AI ארגוניות: שיחות SIP, רכיבי SBC, ספקי STT ו-TTS וניפוי תקלות שמע.",
    speed:
      "קיצרתי את זמן הריצה של הבדיקות ב-70%, מקומית וב-GitLab CI/CD, ובניתי דוחות והתראות אוטומטיים עם Allure, ‏Slack וממשקי Google.",
    crossChain:
      "מצאתי באגים באלגוריתמים חוצי-רשתות, בסביבות הבדיקה והייצור, שסיכנו טוקנים אמיתיים.",
    firstAgents: "הובלתי את השימוש הראשון של החברה בסוכני AI לכתיבת בדיקות ולחקירת באגים.",
    accessibility:
      "הובלתי את הנגישות בכל החברה עם Axe Core, ותיאמתי את התיקונים של כל צוותי הפיתוח.",
    load: "הובלתי בדיקות עומס ומאמץ ל-HTTP ול-WebSocket עם Python Locust.",
    coverage:
      "בניתי תשתיות וכיסוי בדיקות לצד לקוח, לצד שרת ולבלוקצ׳יין, ובדיקות Android עם Appium על אמולטורים ומכשירים פיזיים.",
    mentoring: "הנחיתי מפתחי אוטומציה בתחילת דרכם, וסקרתי את הקוד שלהם.",
    framework: "תכננתי, בניתי והובלתי תשתית אוטומציה לכל החברה, מאפס.",
    tests:
      "כתבתי יותר מ-250 בדיקות אוטומטיות לממשק, ל-API, למסד הנתונים ומקצה לקצה, שחוסכות יותר מ-100 שעות של בדיקה ידנית בכל סבב.",
    shops: "עבדתי עצמאית ובצוותי Agile על מערכות גדולות של מסחר אלקטרוני ושל תפעול פנימי.",
  },
  jobs: {
    audiocodes: {
      field: "שמע ומדיה, נסחרת בנאסד״ק",
      size: "יותר מ-1000 עובדים",
      role: "הנדסת QA ואוטומציה",
      results: { tokens: { name: "פחות טוקנים של AI", value: "עד 95%" } },
    },
    dcentralab: {
      field: "בלוקצ׳יין ו-Web3",
      size: "30 עד 60 עובדים",
      role: "הנדסת אוטומציה",
      results: { speed: { name: "פחות זמן לריצת בדיקות", value: "70%" } },
    },
    adom: {
      field: "פתרונות תוכנה",
      size: "10 עד 20 עובדים",
      role: "הנדסת QA ואוטומציה",
      results: {
        tests: { name: "בדיקות אוטומטיות שכתבתי כאן", value: leftToRight("250+") },
        hours: { name: "חיסכון בבדיקה ידנית בכל סבב", value: "מעל 100 שעות" },
      },
    },
  },
  background: {
    education: {
      title: "השכלה",
      first: "אוטומציה ובדיקות תוכנה, הסמכת ISTQB (2023)",
      second: "לימודי הנדסת מכונות, אוניברסיטת בן-גוריון והמכללה האקדמית ספיר (2022)",
      third: "",
    },
    military: {
      title: "שירות צבאי",
      first: "דרגת סרן במילואים, צה״ל: תפקידי קצונה בחילוץ והצלה קרביים ובאג״ם של חטיבת חי״ר",
      second: "השתתפות בקורס הטיס של חיל האוויר, עם 15 שעות טיסה",
      third: "",
    },
    leadership: {
      title: "הובלה והתנדבות",
      first: "ייסוד משותף של WP Startup: חומרה לבטיחות עובדים ותוכנה עם AI",
      second: "הוראה פרטית במתמטיקה ולקראת הפסיכומטרי",
      third: "התנדבות בבית הספר לחינוך מיוחד פסגת עמיר: שנתיים של חונכות ותכנון פעילויות",
    },
    languages: {
      title: "שפות",
      first: "עברית",
      second: "אנגלית, ברמה אקדמית (C2)",
      third: "",
    },
  },
  explorer: {
    title: "הכישורים, ואיפה רואים אותם",
    intro: "בחרו כישור כדי לראות איפה הוא שימש אותי בעבודה, ואיך הוא נראה בפרויקט הזה.",
    alsoWorksWith: "וגם",
    others:
      "JavaScript, תכנות פונקציונלי, Applitools, ‏Tuskr, ‏Postman, ‏Bitbucket, ‏Confluence, ‏Linear, ‏Argo CD ו-Azure.",
    seeIt: "בפרויקט הזה",
    inAllJobs: "בשימוש בכל שלושת מקומות העבודה",
    fromWork: "דוגמאות מהעבודה",
    used: (skill) => `שימוש ב-${skill}`,
    summary: (skill, isInEveryJob, jobs, examples) => {
      const used = isInEveryJob
        ? "בשימוש בכל מקומות העבודה"
        : jobs.length > 0
          ? `למשל ב-${jobs.join(" וב-")}`
          : "בשימוש בפרויקט הזה";
      const shown = examples > 0 ? `, עם ${counted(examples, "דוגמה אחת", "דוגמאות")} כאן` : "";
      return `${skill}: ${used}${shown}.`;
    },
  },
  skillGroups: {
    automation: "אוטומציית בדיקות",
    ai: "AI",
    quality: "ביצועים ואיכות",
    systems: "מערכות שבדקתי",
    programming: "תכנות",
    delivery: "אספקה וכלים",
  },
  skills: {
    playwright: "Playwright",
    pytest: "pytest",
    selenium: "Selenium",
    puppeteer: "Puppeteer",
    infrastructure: "תשתיות בדיקה",
    appium: "Appium ו-Android",
    allure: "Allure",
    "ai-agents": "סוכני AI",
    locust: "בדיקות עומס עם Locust",
    "axe-core": "נגישות עם Axe Core",
    api: "ממשקי API",
    databases: "מסדי נתונים",
    "end-to-end": "תהליכים מקצה לקצה",
    voice: "קול ומדיה",
    blockchain: "בלוקצ׳יין ו-Web3",
    python: "Python",
    typescript: "TypeScript",
    oop: "OOP ותבניות עיצוב",
    gitlab: "GitLab CI/CD",
    github: "GitHub",
    tracking: "Jira, ‏ReportPortal ו-Gerrit",
    alerts: "ממשקי Slack ו-Google",
  },
  examples: {
    browserTests: "בדיקות דפדפן של שתי חנויות ושל האתר הזה",
    playwrightClasses: "המחלקות שלי שעוטפות את Playwright",
    latestRuns: "תוצאות הריצות האחרונות",
    allTests: "כל הבדיקות, לפי סוג",
    managers: "מנהל אחד לכל אתר נבדק",
    sharedChecks: "האימותים והכלים המשותפים לכל הבדיקות",
    pageClasses: "מחלקה אחת לכל עמוד נבדק",
    launchAllure: "הפעלה לדוגמה והורדה של דוח Allure",
    safeReports: "דוחות שמסתירים סודות",
    agents: "סוכנים שמתכננים, כותבים וסוקרים בדיקות",
    mcpServer: "שרת MCP שמאפשר לסוכנים לקרוא ריצות",
    agentDemo: "הדגמה של סוכן בעבודה",
    loadTests: "בדיקות עומס על המוצרים של חנות",
    launchLoad: "הפעלת עומס לדוגמה והורדה של הדוח",
    accessibilityTests: "בדיקות נגישות",
    launchAccessibility: "הפעלה לדוגמה והורדה של דוח נגישות",
    apiTests: "בדיקות API של חנות ושל האתר הזה",
    apiClasses: "מחלקה אחת לכל משאב API",
    storage: "איך האתר הזה שומר מקרים, באגים וריצות",
    journey: "מלקוח חדש ועד החשבונית הראשונה",
    project: "הבדיקות, הכלים והשרת של הפרויקט",
    website: "האתר שאתם רואים עכשיו",
    pageObjects: "Page Objects, מחלקה אחת לכל עמוד",
    checks: "האימותים שמאחורי כל בדיקה",
    repository: "המאגר הציבורי",
    pipelines: "תהליכי ה-CI שלו",
  },
};
