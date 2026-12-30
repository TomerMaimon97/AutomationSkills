import { Skeleton } from "@astryxdesign/core/Skeleton";
import { Bug, CirclePlay, Gauge, PiggyBank, ShieldCheck, Workflow } from "lucide-react";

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
import { add } from "../dashboard/totals";
import { Sections } from "../sections/Sections";

const SECTIONS = [
  { id: "overview", label: "Overview", icon: Gauge },
  { id: "benefits", label: "Benefits", icon: PiggyBank },
  { id: "coverage", label: "Coverage", icon: ShieldCheck },
  { id: "bugs", label: "Bugs", icon: Bug },
  { id: "runs", label: "Runs", icon: CirclePlay },
  { id: "how-it-works", label: "How it works", icon: Workflow },
];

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
    <Sections label="Sections of the dashboard" items={isLoaded ? SECTIONS : []}>
      <section id="overview" className="story-section overview" tabIndex={-1} aria-label="Overview">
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
    </Sections>
  );
}
