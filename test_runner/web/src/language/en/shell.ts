export const shell = {
  dashboard: "Dashboard",
  about: "About",
  cases: "Test cases",
  plans: "Test plans",
  bugs: "Bugs",
  runs: "Test runs",
  map: "Map",
  launcher: "Launcher",
  integrations: "Integrations",
  website: "Website",
  allSites: "All sites",
  language: "Language",
  useLight: "Use light colours",
  useDark: "Use dark colours",
  notFound: {
    title: "There is no such page",
    text: "The address may be mistyped, or the page has moved.",
    openCases: "Open test cases",
  },
  mapPage: {
    intro:
      "The sites that we test, and their pages. Drag to move around, and open a page to see its test cases.",
    notLoaded: "The map could not be loaded",
    automated: (share: number) => `${share}% automated`,
  },
};
