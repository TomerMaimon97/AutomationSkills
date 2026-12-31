import { LinkProvider } from "@astryxdesign/core/Link";
import { lazy, StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Route, Routes } from "react-router";

import "./app.css";
// After app.css, whose rules it changes.
import "./motion.css";
import "./alive.css";
import { SessionProvider } from "./api/session";
import { RouterLink } from "./components/RouterLink";
import { Shell } from "./components/Shell";
import { bugs } from "./kinds/bugs";
import { cases } from "./kinds/cases";
import { LanguageProvider, rememberedLanguage } from "./language/Language";
import { DashboardPage } from "./pages/DashboardPage";
import { NotFoundPage } from "./pages/NotFoundPage";
import { ColorModeProvider } from "./theme/ColorMode";

// Most visits start at the dashboard, so the other pages load when they are opened.
const ListPage = lazy(() =>
  import("./pages/ListPage").then((page) => ({ default: page.ListPage })),
);
const forms = () => import("./pages/FormPages");
const NewPage = lazy(() => forms().then((page) => ({ default: page.NewPage })));
const EditPage = lazy(() => forms().then((page) => ({ default: page.EditPage })));
const RecordPage = lazy(() =>
  import("./pages/RecordPage").then((page) => ({ default: page.RecordPage })),
);

const RunListPage = lazy(() =>
  import("./pages/RunListPage").then((page) => ({ default: page.RunListPage })),
);
// Only this page needs React Flow, so only its visitors load it.
const MapPage = lazy(() =>
  import("./pages/MapPage").then((page) => ({ default: page.MapPage })),
);
const IntegrationsPage = lazy(() =>
  import("./pages/IntegrationsPage").then((page) => ({ default: page.IntegrationsPage })),
);
const RunPage = lazy(() =>
  import("./pages/RunPage").then((page) => ({ default: page.RunPage })),
);

const LauncherPage = lazy(() =>
  import("./pages/LauncherPage").then((page) => ({ default: page.LauncherPage })),
);
const PlansPage = lazy(() =>
  import("./pages/PlansPage").then((page) => ({ default: page.PlansPage })),
);

const AboutPage = lazy(() =>
  import("./pages/AboutPage").then((page) => ({ default: page.AboutPage })),
);

const root = document.getElementById("root");
if (!root) throw new Error("The page has no root element");

// The texts come first, so that no visitor sees another language for a moment.
const language = await rememberedLanguage();

createRoot(root).render(
  <StrictMode>
    <LanguageProvider initial={language}>
      <ColorModeProvider>
        <BrowserRouter>
          <LinkProvider component={RouterLink}>
            <SessionProvider>
              <Routes>
                <Route element={<Shell />}>
                  <Route index element={<DashboardPage />} />
                  {/* The key starts a page afresh when the kind changes. */}
                  <Route path="cases" element={<ListPage key="cases" kind={cases} />} />
                  <Route path="cases/new" element={<NewPage key="cases" kind={cases} />} />
                  <Route path="cases/:id" element={<RecordPage key="cases" kind={cases} />} />
                  <Route path="cases/:id/edit" element={<EditPage key="cases" kind={cases} />} />
                  <Route path="bugs" element={<ListPage key="bugs" kind={bugs} />} />
                  <Route path="bugs/new" element={<NewPage key="bugs" kind={bugs} />} />
                  <Route path="bugs/:id" element={<RecordPage key="bugs" kind={bugs} />} />
                  <Route path="bugs/:id/edit" element={<EditPage key="bugs" kind={bugs} />} />
                  <Route path="runs" element={<RunListPage />} />
                  <Route path="runs/:id" element={<RunPage />} />
                  <Route path="map" element={<MapPage />} />
                  <Route path="plans" element={<PlansPage />} />
                  <Route path="launcher" element={<LauncherPage />} />
                  <Route path="integrations" element={<IntegrationsPage />} />
                  <Route path="about" element={<AboutPage />} />
                  <Route path="*" element={<NotFoundPage />} />
                </Route>
              </Routes>
            </SessionProvider>
          </LinkProvider>
        </BrowserRouter>
      </ColorModeProvider>
    </LanguageProvider>
  </StrictMode>,
);
