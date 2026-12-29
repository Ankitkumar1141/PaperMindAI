import { Suspense, lazy } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { AuthProvider } from "./context/AuthContext";
import { ToastProvider } from "./context/ToastContext";
import { DashboardLayout } from "./layouts/DashboardLayout";
import { LandingPage } from "./pages/LandingPage";

const DashboardOverview = lazy(() =>
  import("./pages/DashboardOverview").then((m) => ({ default: m.DashboardOverview }))
);
const LibraryPage = lazy(() =>
  import("./pages/LibraryPage").then((m) => ({ default: m.LibraryPage }))
);
const ChatPage = lazy(() =>
  import("./pages/ChatPage").then((m) => ({ default: m.ChatPage }))
);
const SummarizationPage = lazy(() =>
  import("./pages/SummarizationPage").then((m) => ({ default: m.SummarizationPage }))
);
const ComparisonPage = lazy(() =>
  import("./pages/ComparisonPage").then((m) => ({ default: m.ComparisonPage }))
);
const ResearchGapsPage = lazy(() =>
  import("./pages/ResearchGapsPage").then((m) => ({ default: m.ResearchGapsPage }))
);
const SearchPage = lazy(() =>
  import("./pages/SearchPage").then((m) => ({ default: m.SearchPage }))
);
const TranslationPage = lazy(() =>
  import("./pages/TranslationPage").then((m) => ({ default: m.TranslationPage }))
);
const AudioPage = lazy(() =>
  import("./pages/AudioPage").then((m) => ({ default: m.AudioPage }))
);
const ReportsPage = lazy(() =>
  import("./pages/ReportsPage").then((m) => ({ default: m.ReportsPage }))
);
const SettingsPage = lazy(() =>
  import("./pages/SettingsPage").then((m) => ({ default: m.SettingsPage }))
);

function RouteFallback() {
  return (
    <div className="p-6 space-y-4">
      <div className="animate-pulse h-8 w-56 bg-zinc-200/70 rounded-lg" />
      <div className="animate-pulse h-64 w-full bg-zinc-200/70 rounded-xl" />
    </div>
  );
}

export function App() {
  return (
    <ErrorBoundary>
      <ToastProvider>
        <AuthProvider>
          <BrowserRouter>
            <Suspense fallback={<RouteFallback />}>
              <Routes>
                <Route path="/" element={<LandingPage />} />
                <Route path="/login" element={<Navigate to="/dashboard" replace />} />
                <Route path="/register" element={<Navigate to="/dashboard" replace />} />

                <Route
                  path="/dashboard"
                  element={
                    <ProtectedRoute>
                      <DashboardLayout />
                    </ProtectedRoute>
                  }
                >
                  <Route index element={<DashboardOverview />} />
                  <Route path="library" element={<LibraryPage />} />
                  <Route path="assistant" element={<ChatPage />} />
                  <Route path="summaries" element={<SummarizationPage />} />
                  <Route path="comparison" element={<ComparisonPage />} />
                  <Route path="research-gaps" element={<ResearchGapsPage />} />
                  <Route path="search" element={<SearchPage />} />
                  <Route path="translation" element={<TranslationPage />} />
                  <Route path="audio" element={<AudioPage />} />
                  <Route path="reports" element={<ReportsPage />} />
                  <Route path="settings" element={<SettingsPage />} />
                </Route>

                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </Suspense>
          </BrowserRouter>
        </AuthProvider>
      </ToastProvider>
    </ErrorBoundary>
  );
}

export default App;
