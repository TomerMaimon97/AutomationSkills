export const services = {
  stages: {
    test: "Test",
    run: "Run",
    report: "Report",
    track: "Track",
    fix: "Fix",
    release: "Release",
  },
  agent: "AI agent",
  communityServer: "Community MCP server",
  tools: {
    playwright: {
      text: "Opens a page in a browser, tries it, and finds the locators for a new test.",
      role: "Browser tests",
    },
    postman: {
      text: "Keeps the API requests of the team, and tries them before they become tests.",
      role: "API requests",
    },
    jenkins: {
      text: "Starts the tests after a change or every night, and keeps the log of each build.",
      role: "Pipelines",
    },
    grafana: {
      text: "Shows how the servers cope during a load test, and warns when they slow down.",
      role: "Server load",
    },
    gmail: { text: "Emails the summary of a run to the people who need it.", role: "Emails" },
    chat: { text: "Posts the results of a run in the space of the team.", role: "Team space" },
    slack: {
      text: "Tells the team which tests failed, and finds what was already said about them.",
      role: "Team messages",
    },
    sheets: {
      text: "Holds test data, and collects results to compare them over time.",
      role: "Comparisons",
    },
    drive: {
      text: "Stores the reports of earlier runs, and finds them again.",
      role: "Stored reports",
    },
    jira: {
      text: "Turns a real defect into a work item, and updates it once the test passes.",
      role: "Work and bugs",
    },
    tuskr: {
      text: "Looks up test cases and runs, adds new cases, and marks them as automated.",
      role: "Test cases",
    },
    calendar: {
      text: "Plans test cycles and release dates, and finds a time that suits the team.",
      role: "Dates",
    },
    github: {
      text: "Reads the code and its issues, and opens the fix as a pull request.",
      role: "Code and reviews",
    },
    sentry: { text: "Finds the error in the application behind a failed test.", role: "Errors" },
    vercel: { text: "Checks the deployment of a fix, and reads its logs.", role: "Website" },
    supabase: {
      text: "Looks at the tables and logs of the database when stored data is wrong.",
      role: "Database",
    },
    allure: {
      text: "Turns the results of a run into a report that shows every step of every test.",
      role: "Test reports",
    },
    testRunner: {
      text: "This website. It keeps the test cases, the bugs and the results of every run.",
      role: "Runs and history",
    },
    agent: {
      text: "Reads, compares and drafts across all the tools. People approve what matters.",
      role: "Uses each tool through its MCP server",
    },
  },
};
