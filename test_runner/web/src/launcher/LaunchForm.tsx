import { Button } from "@astryxdesign/core/Button";
import { HStack } from "@astryxdesign/core/HStack";
import { Icon } from "@astryxdesign/core/Icon";
import { MultiSelector } from "@astryxdesign/core/MultiSelector";
import { NumberInput } from "@astryxdesign/core/NumberInput";
import { SegmentedControl, SegmentedControlItem } from "@astryxdesign/core/SegmentedControl";
import { Selector } from "@astryxdesign/core/Selector";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { Switch } from "@astryxdesign/core/Switch";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import { Rocket } from "lucide-react";
import { useState, type ReactNode } from "react";

import type { SiteName } from "../api/client";
import { useSession } from "../api/session";
import { useAll } from "../api/useAll";
import { Problem } from "../components/Problem";
import { ENVIRONMENTS, SITES, words, type Option } from "../kinds/kind";
import {
  chosenCases,
  command,
  prepare,
  type Browser,
  type Bug,
  type Case,
  type Environment,
  type Launch,
  type Settings,
  type Suite,
} from "./launch";

const SUITES: Option[] = [
  { value: "all", label: "All" },
  { value: "smoke", label: "Smoke" },
  { value: "api", label: "API" },
  { value: "ui", label: "UI" },
  { value: "accessibility", label: "Accessibility" },
];
const BROWSERS: Option[] = [
  { value: "chromium", label: "Chromium" },
  { value: "firefox", label: "Firefox" },
  { value: "webkit", label: "WebKit" },
];
/** Where each site can be tested. The first is chosen when the site changes. */
const HOMES: Record<SiteName, Environment[]> = {
  toolshop: ["staging", "preprod", "prod"],
  saucedemo: ["prod"],
  test_runner: ["preprod"],
};
/** The `max_workers` of `config/sites`. pytest refuses more, to spare sites of other people. */
const MOST_NODES: Record<Environment, number> = { staging: 2, preprod: 4, prod: 2 };

export function startingSettings(site: SiteName | ""): Settings {
  const chosen = site || "toolshop";
  return {
    site: chosen,
    environment: HOMES[chosen][0] ?? "preprod",
    suite: "all",
    pages: [],
    browser: "chromium",
    workers: 2,
    hasRetries: false,
  };
}

interface LaunchFormProps {
  initial: Settings;
  onLaunch: (launch: Launch) => void;
}

/** Everything that can be chosen about a launch, and what it comes down to. */
export function LaunchForm({ initial, onLaunch }: LaunchFormProps) {
  const { api } = useSession();
  const [settings, setSettings] = useState(initial);
  const [refusal, setRefusal] = useState<Error>();
  const { site, environment, suite, pages, browser, workers, hasRetries } = settings;
  const cases = useAll<Case>(`/api/cases?site=${site}&automation=automated`);
  const bugs = useAll<Bug>(`/api/bugs?site=${site}&status=open`);
  const error = cases.error ?? bugs.error;

  const set = (change: Partial<Settings>) => setSettings({ ...settings, ...change });
  const chosen = cases.items && chosenCases(cases.items, settings);
  const names = [...new Set(cases.items?.map(({ content }) => content.page))].sort();
  const launch = async () => {
    if (!chosen || !bugs.items) return;
    setRefusal(undefined);
    try {
      onLaunch(await prepare(api, chosen, bugs.items, settings));
    } catch (problem) {
      setRefusal(problem as Error);
    }
  };

  return (
    <VStack gap={6}>
      <div className="launch-form">
        <Setting name="Where">
          <Selector
            label="Site"
            options={SITES}
            value={site}
            onChange={(value) => setSettings(startingSettings(value as SiteName))}
          />
          <Choice
            label="Environment"
            options={ENVIRONMENTS.filter(({ value }) =>
              HOMES[site].includes(value as Environment),
            )}
            value={environment}
            onChange={(value) => {
              const next = value as Environment;
              set({ environment: next, workers: Math.min(workers, MOST_NODES[next]) });
            }}
          />
          <Selector
            label="Browser"
            options={BROWSERS}
            value={browser}
            onChange={(value) => set({ browser: value as Browser })}
          />
        </Setting>
        <Setting name="What">
          <Choice
            label="Tests"
            isWide
            options={SUITES}
            value={suite}
            onChange={(value) => set({ suite: value as Suite })}
          />
          <MultiSelector
            label="Pages"
            placeholder="All pages"
            hasClear
            options={names.map((name) => ({ value: name, label: words(name) }))}
            value={pages}
            onChange={(value) => set({ pages: value })}
          />
        </Setting>
        <Setting name="How">
          <NumberInput
            label="Nodes"
            description={`Tests that run in parallel, at most ${MOST_NODES[environment]} on ${environment}`}
            min={1}
            max={MOST_NODES[environment]}
            isIntegerOnly
            hasNumberSteppers
            value={workers}
            onChange={(value) => set({ workers: value ?? 1 })}
          />
          <Switch
            label="Try failed tests once more"
            value={hasRetries}
            onChange={(value) => set({ hasRetries: value })}
          />
        </Setting>
      </div>

      {error && (
        <Problem
          title="The tests could not be loaded"
          error={error}
          action={{
            label: "Try again",
            onClick: () => {
              cases.reload();
              bugs.reload();
            },
          }}
        />
      )}
      {refusal && <Problem title="The launch could not start" error={refusal} />}
      {!error && !(chosen && bugs.items) && <Skeleton height={96} />}
      {!error && chosen && bugs.items && (
        <div className="launch-bar">
          <VStack gap={1}>
            <div role="status">
              <Text weight="medium" hasTabularNumbers>
                {summary(chosen)}
              </Text>
            </div>
            {chosen.length > 0 && <code className="command">{command(chosen, settings)}</code>}
          </VStack>
          <Button
            label="Launch"
            variant="primary"
            size="lg"
            icon={<Icon icon={Rocket} size="sm" color="inherit" />}
            isDisabled={chosen.length === 0}
            clickAction={launch}
          />
        </div>
      )}
    </VStack>
  );
}

function summary(cases: Case[]): string {
  if (cases.length === 0) return "No tests match. Choose other tests, pages or environment.";
  const pages = new Set(cases.map(({ content }) => content.page)).size;
  const tests = cases.length === 1 ? "1 test case" : `${cases.length} test cases`;
  return `${tests} on ${pages === 1 ? "1 page" : `${pages} pages`}`;
}

function Setting({ name, children }: { name: string; children: ReactNode }) {
  return (
    <fieldset className="setting">
      <legend>{name}</legend>
      {children}
    </fieldset>
  );
}

function Choice(props: {
  label: string;
  options: Option[];
  value: string;
  onChange: (value: string) => void;
  isWide?: boolean;
}) {
  const { label, options, value, onChange, isWide = false } = props;
  return (
    <VStack gap={1} className={isWide ? "wide" : undefined}>
      <Text color="secondary" aria-hidden="true">
        {label}
      </Text>
      <HStack className="choice">
        <SegmentedControl label={label} value={value} onChange={onChange}>
          {options.map((option) => (
            <SegmentedControlItem key={option.value} {...option} />
          ))}
        </SegmentedControl>
      </HStack>
    </VStack>
  );
}
