// Makes an empty Allure report, which the Launcher page fills with the results of a launch.
// It is the same report that `npx allure awesome --single-file` makes for a real run.
import { mkdir, writeFile } from "node:fs/promises";

// The package does not offer its generator by name, so its version is fixed in package.json.
import { generateStaticFiles } from "../node_modules/@allurereport/plugin-awesome/dist/generators.js";

const OPTIONS = /window\.allureReportOptions = \{.*\}/;
const DATA = "window.allureReportDataReady = true;";
const ANALYTICS =
  /<script async src="https:\/\/www\.googletagmanager\.com[^>]*><\/script>\s*<script>[\s\S]*?<\/script>/;

let page = "";
await generateStaticFiles({
  id: "awesome",
  reportName: "%NAME%",
  reportUuid: "",
  allureVersion: "3.34.1",
  singleFile: true,
  reportDataFiles: [],
  // The charts that `src/launcher/allureReport.ts` fills. Others would only make the file larger.
  requiredAssetFeatures: ["chart-bar", "chart-pie"],
  reportFiles: { addFile: async (_name, content) => void (page = content.toString()) },
});

/** Another version of Allure may look different, and the build should then stop. */
function change(part, replacement) {
  const next = page.replace(part, () => replacement);
  if (next === page) throw new Error(`Allure's report has no ${part}`);
  page = next;
}

change(OPTIONS, "window.allureReportOptions = %OPTIONS%");
change(DATA, `window.allureReportData = %DATA%; ${DATA}`);
// Whoever opens a downloaded report is not reported to Google.
change(ANALYTICS, "");

await mkdir("public", { recursive: true });
// Text and not a page, because the website only reads it.
await writeFile("public/allure-report.txt", page);
