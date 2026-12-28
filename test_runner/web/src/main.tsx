import { LinkProvider } from "@astryxdesign/core/Link";
import { Theme } from "@astryxdesign/core/theme";
import { lazy, StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Navigate, Route, Routes } from "react-router";

import "./app.css";
import { SessionProvider } from "./api/session";
import { RouterLink } from "./components/RouterLink";
import { Shell } from "./components/Shell";
import { bugs } from "./kinds/bugs";
import { cases } from "./kinds/cases";
import { ListPage } from "./pages/ListPage";
import { NotFoundPage } from "./pages/NotFoundPage";
import { furrowTheme } from "./theme/furrow.js";

// Most visits read a list, so the other pages load when they are opened.
const forms = () => import("./pages/FormPages");
const NewPage = lazy(() => forms().then((page) => ({ default: page.NewPage })));
const EditPage = lazy(() => forms().then((page) => ({ default: page.EditPage })));
const RecordPage = lazy(() =>
  import("./pages/RecordPage").then((page) => ({ default: page.RecordPage })),
);
const SignInPage = lazy(() =>
  import("./pages/SignInPage").then((page) => ({ default: page.SignInPage })),
);

const RunListPage = lazy(() =>
  import("./pages/RunListPage").then((page) => ({ default: page.RunListPage })),
);
const RunPage = lazy(() =>
  import("./pages/RunPage").then((page) => ({ default: page.RunPage })),
);

const root = document.getElementById("root");
if (!root) throw new Error("The page has no root element");

createRoot(root).render(
  <StrictMode>
    <Theme theme={furrowTheme} mode="light">
      <BrowserRouter>
        <LinkProvider component={RouterLink}>
          <SessionProvider>
            <Routes>
              <Route element={<Shell />}>
                <Route index element={<Navigate to="/cases" replace />} />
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
                <Route path="sign-in" element={<SignInPage />} />
                <Route path="*" element={<NotFoundPage />} />
              </Route>
            </Routes>
          </SessionProvider>
        </LinkProvider>
      </BrowserRouter>
    </Theme>
  </StrictMode>,
);
