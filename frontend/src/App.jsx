import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import { AdminRoute, ProtectedRoute } from "./components/ProtectedRoute";
import { AuthProvider } from "./context/AuthContext";
import AdminPage from "./pages/AdminPage";
import AIPlannerPage from "./pages/AIPlannerPage";
import AssistantPage from "./pages/AssistantPage";
import BudgetPage from "./pages/BudgetPage";
import CreateTripPage from "./pages/CreateTripPage";
import DashboardPage from "./pages/DashboardPage";
import DestinationDetailPage from "./pages/DestinationDetailPage";
import ExplorePage from "./pages/ExplorePage";
import GroupTravelPage from "./pages/GroupTravelPage";
import JournalPage from "./pages/JournalPage";
import LandingPage from "./pages/LandingPage";
import LoginPage from "./pages/LoginPage";
import MapPage from "./pages/MapPage";
import ProfilePage from "./pages/ProfilePage";
import RegisterPage from "./pages/RegisterPage";
import SavedPage from "./pages/SavedPage";
import TripDetailPage from "./pages/TripDetailPage";
import TripsPage from "./pages/TripsPage";
import WeatherPage from "./pages/WeatherPage";

function AppShell({ children }) {
  return <Layout>{children}</Layout>;
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          {/* Public discovery pages inside clean shell */}
          <Route path="/explore" element={<AppShell><ExplorePage /></AppShell>} />
          <Route path="/destinations/:id" element={<AppShell><DestinationDetailPage /></AppShell>} />
          <Route path="/map" element={<AppShell><MapPage /></AppShell>} />
          <Route path="/weather" element={<AppShell><WeatherPage /></AppShell>} />

          {/* Protected routes */}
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

          {/* Admin only */}
          <Route path="/admin" element={<AdminRoute><AppShell><AdminPage /></AppShell></AdminRoute>} />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
