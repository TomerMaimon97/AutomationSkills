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
import { LiveTest } from "../dashboard/live/LiveTest";
import { Figures } from "../dashboard/Figures";
import { Project } from "../dashboard/Project";
import { Runs } from "../dashboard/Runs";
import { Section } from "../dashboard/Section";
import { add } from "../dashboard/totals";
import { useLanguage } from "../language/Language";
import { Sections } from "../sections/Sections";

/** They are there before the numbers load, and without them. */
const DESCRIPTION = [
  { id: "overview", icon: Gauge },
  { id: "tomer", icon: UserRound },
  { id: "project", icon: FlaskConical },
  { id: "code", icon: CodeXml },
] as const;

const SECTIONS = [
  ...DESCRIPTION,
  { id: "benefits", icon: PiggyBank },
  { id: "coverage", icon: ShieldCheck },
  { id: "bugs", icon: Bug },
  { id: "runs", icon: CirclePlay },
  { id: "howItWorks", icon: Workflow },
] as const;

/** Who built this and how, then the story of the chosen site: what is tested, what that saves, and what it found. */
export function DashboardPage() {
  const { site, onSite } = useSite();
  const { texts } = useLanguage();
  const { dashboard } = texts;
  const summary = useLoaded<PageSummary[]>("/api/dashboard");
  const runs = useLoaded<RunList>(onSite("/api/runs"));
  const error = summary.error ?? runs.error;
  const pages = summary.data?.filter((page) => !site || page.site === site);
  const latest = runs.data?.items;
  const isLoaded = !error && pages && latest;
  const sections = (isLoaded ? SECTIONS : DESCRIPTION).map((section) => ({
    ...section,
    label: dashboard.sections[section.id],
  }));
  return (
    <Sections label={dashboard.menu} items={sections}>
      <section id="overview" className="story-section overview" tabIndex={-1} aria-label={dashboard.sections.overview}>
        <div className="hero">
          <Introduction />
          <LiveTest />
        </div>
        {error && (
          <Problem
            title={dashboard.notLoaded}
            error={error}
            action={{
              label: texts.actions.tryAgain,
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
            id="howItWorks"
            title={dashboard.sections.howItWorks}
            text={dashboard.howItWorks.text}
          >
            <HowItWorks />
          </Section>
        </>
      )}
    </Sections>
  );
}
