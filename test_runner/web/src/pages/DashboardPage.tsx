import { Skeleton } from "@astryxdesign/core/Skeleton";

import type { PageSummary, RunList } from "../api/client";
import { useSite } from "../api/site";
import { useLoaded } from "../api/useLoaded";
import { HowItWorks } from "../components/HowItWorks";
import { Introduction } from "../components/Introduction";
import { Problem } from "../components/Problem";
import { RepositoryFolders } from "../components/RepositoryFolders";
import { Benefits } from "../dashboard/Benefits";
import { Bugs } from "../dashboard/Bugs";
import { Coverage } from "../dashboard/Coverage";
import "../dashboard/dashboard.css";
import { Figures } from "../dashboard/Figures";
import { Runs } from "../dashboard/Runs";
import { Section } from "../dashboard/Section";
import { SectionMenu } from "../dashboard/SectionMenu";
import { add } from "../dashboard/totals";

/** The story of the chosen site: what is tested, what that saves, and what it found. */
export function DashboardPage() {
  const { site, onSite } = useSite();
  const summary = useLoaded<PageSummary[]>("/api/dashboard");
  const runs = useLoaded<RunList>(onSite("/api/runs"));
  const error = summary.error ?? runs.error;
  const pages = summary.data?.filter((page) => !site || page.site === site);
  const latest = runs.data?.items;
  const isLoaded = !error && pages && latest;
  return (
    <div className="story">
      <div className="story-menu">{isLoaded && <SectionMenu />}</div>
      <div className="story-sections">
        <section id="overview" className="story-section overview" aria-label="Overview">
          <div className="hero">
            <Introduction />
          </div>
          {error && (
            <Problem
              title="The dashboard could not be loaded"
              error={error}
              action={{
                label: "Try again",
                onClick: () => {
                  summary.reload();
                  runs.reload();
                },
              }}
            />
          )}
          {!error && !isLoaded && <Skeleton height={320} />}
          {isLoaded && <Figures pages={pages} runs={latest} />}
        </section>
        {isLoaded && (
          <>
            <Benefits automated={add(pages).automated} />
            <Coverage pages={pages} />
            <Bugs pages={pages} />
            <Runs runs={latest} />
            <Section
              id="how-it-works"
              title="How it works"
              text="Four steps, from a test case to a bug."
            >
              <HowItWorks />
              <RepositoryFolders />
            </Section>
          </>
        )}
      </div>
    </div>
  );
}
