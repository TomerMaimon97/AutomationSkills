import { Skeleton } from "@astryxdesign/core/Skeleton";
import {
  Bug,
  CirclePlay,
  CodeXml,
  FlaskConical,
  Gauge,
  PiggyBank,
  ShieldCheck,
  UserRound,
  Workflow,
} from "lucide-react";

import type { PageSummary, RunList } from "../api/client";
import { useSite } from "../api/site";
import { useLoaded } from "../api/useLoaded";
import { HowItWorks } from "../components/HowItWorks";
import { Introduction } from "../components/Introduction";
import { Problem } from "../components/Problem";
import { Benefits } from "../dashboard/Benefits";
import { Bugs } from "../dashboard/Bugs";
import { CodeDesign } from "../dashboard/CodeDesign";
import { Coverage } from "../dashboard/Coverage";
import { Creator } from "../dashboard/Creator";
import "../dashboard/dashboard.css";
import { Figures } from "../dashboard/Figures";
import { Project } from "../dashboard/Project";
import { Runs } from "../dashboard/Runs";
import { Section } from "../dashboard/Section";
import { add } from "../dashboard/totals";
import { Sections } from "../sections/Sections";

/** They are there before the numbers load, and without them. */
const DESCRIPTION = [
  { id: "overview", label: "Overview", icon: Gauge },
  { id: "tomer", label: "Tomer", icon: UserRound },
  { id: "project", label: "Project", icon: FlaskConical },
  { id: "code", label: "Code", icon: CodeXml },
];

const SECTIONS = [
  ...DESCRIPTION,
  { id: "benefits", label: "Benefits", icon: PiggyBank },
  { id: "coverage", label: "Coverage", icon: ShieldCheck },
  { id: "bugs", label: "Bugs", icon: Bug },
  { id: "runs", label: "Runs", icon: CirclePlay },
  { id: "how-it-works", label: "How it works", icon: Workflow },
];

/** Who built this and how, then the story of the chosen site: what is tested, what that saves, and what it found. */
export function DashboardPage() {
  const { site, onSite } = useSite();
  const summary = useLoaded<PageSummary[]>("/api/dashboard");
  const runs = useLoaded<RunList>(onSite("/api/runs"));
  const error = summary.error ?? runs.error;
  const pages = summary.data?.filter((page) => !site || page.site === site);
  const latest = runs.data?.items;
  const isLoaded = !error && pages && latest;
  return (
    <Sections label="Sections of the dashboard" items={isLoaded ? SECTIONS : DESCRIPTION}>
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
      <Creator />
      <Project />
      <CodeDesign />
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
          </Section>
        </>
      )}
    </Sections>
  );
}
