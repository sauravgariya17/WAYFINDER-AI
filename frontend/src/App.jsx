import { lazy, Suspense } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import { AdminRoute, ProtectedRoute } from "./components/ProtectedRoute";
import { AuthProvider } from "./context/AuthContext";

const AdminPage = lazy(() => import("./pages/AdminPage"));
const AIPlannerPage = lazy(() => import("./pages/AIPlannerPage"));
const AssistantPage = lazy(() => import("./pages/AssistantPage"));
const BudgetPage = lazy(() => import("./pages/BudgetPage"));
const CreateTripPage = lazy(() => import("./pages/CreateTripPage"));
const DashboardPage = lazy(() => import("./pages/DashboardPage"));
const DestinationDetailPage = lazy(() => import("./pages/DestinationDetailPage"));
const ExplorePage = lazy(() => import("./pages/ExplorePage"));
const GroupTravelPage = lazy(() => import("./pages/GroupTravelPage"));
const JournalPage = lazy(() => import("./pages/JournalPage"));
const LandingPage = lazy(() => import("./pages/LandingPage"));
const LoginPage = lazy(() => import("./pages/LoginPage"));
const MapPage = lazy(() => import("./pages/MapPage"));
const ProfilePage = lazy(() => import("./pages/ProfilePage"));
const RegisterPage = lazy(() => import("./pages/RegisterPage"));
const SavedPage = lazy(() => import("./pages/SavedPage"));
const TripDetailPage = lazy(() => import("./pages/TripDetailPage"));
const TripsPage = lazy(() => import("./pages/TripsPage"));
const WeatherPage = lazy(() => import("./pages/WeatherPage"));

function AppShell({ children }) {
  return <Layout>{children}</Layout>;
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Suspense fallback={<main style={{ minHeight: "100vh", display: "grid", placeItems: "center" }}>Loading WAYFINDER AI…</main>}>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />

            <Route path="/explore" element={<AppShell><ExplorePage /></AppShell>} />
            <Route path="/destinations/:id" element={<AppShell><DestinationDetailPage /></AppShell>} />
            <Route path="/map" element={<AppShell><MapPage /></AppShell>} />
            <Route path="/weather" element={<AppShell><WeatherPage /></AppShell>} />

            <Route path="/dashboard" element={<ProtectedRoute><AppShell><DashboardPage /></AppShell></ProtectedRoute>} />
            <Route path="/trips" element={<ProtectedRoute><AppShell><TripsPage /></AppShell></ProtectedRoute>} />
            <Route path="/trips/new" element={<ProtectedRoute><AppShell><CreateTripPage /></AppShell></ProtectedRoute>} />
            <Route path="/trips/:id" element={<ProtectedRoute><AppShell><TripDetailPage /></AppShell></ProtectedRoute>} />
            <Route path="/ai-planner" element={<ProtectedRoute><AppShell><AIPlannerPage /></AppShell></ProtectedRoute>} />
            <Route path="/assistant" element={<ProtectedRoute><AppShell><AssistantPage /></AppShell></ProtectedRoute>} />
            <Route path="/budget" element={<ProtectedRoute><AppShell><BudgetPage /></AppShell></ProtectedRoute>} />
            <Route path="/saved" element={<ProtectedRoute><AppShell><SavedPage /></AppShell></ProtectedRoute>} />
            <Route path="/groups" element={<ProtectedRoute><AppShell><GroupTravelPage /></AppShell></ProtectedRoute>} />
            <Route path="/journal" element={<ProtectedRoute><AppShell><JournalPage /></AppShell></ProtectedRoute>} />
            <Route path="/profile" element={<ProtectedRoute><AppShell><ProfilePage /></AppShell></ProtectedRoute>} />

            <Route path="/admin" element={<AdminRoute><AppShell><AdminPage /></AppShell></AdminRoute>} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Suspense>
      </BrowserRouter>
    </AuthProvider>
  );
}
