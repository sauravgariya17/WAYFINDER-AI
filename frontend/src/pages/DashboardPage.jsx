import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  BookOpen,
  Calendar,
  Dice5,
  Heart,
  Luggage,
  Plus,
  Sparkles,
  Wallet,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

export default function DashboardPage() {
  const { user } = useAuth();
  const [trips, setTrips] = useState([]);
  const [saved, setSaved] = useState([]);
  const [memories, setMemories] = useState([]);
  const [invitations, setInvitations] = useState([]);
  const [surprise, setSurprise] = useState(null);
  const [surpriseLoading, setSurpriseLoading] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.trips().catch(() => []),
      api.savedDestinations().catch(() => []),
      api.memories().catch(() => []),
      api.myInvitations().catch(() => []),
    ]).then(([t, s, m, inv]) => {
      setTrips(t);
      setSaved(s);
      setMemories(m);
      setInvitations(inv.filter((i) => i.status === "pending"));
      setLoading(false);
    });
  }, []);

  const totalBudget = trips.reduce((acc, t) => acc + Number(t.budget || 0), 0);
  const totalSpent = trips.reduce((acc, t) => acc + Number(t.total_spent || 0), 0);

  const handleSurpriseMe = async () => {
    setSurpriseLoading(true);
    try {
      const data = await api.surpriseMe({ budget: 18000, days: 3, interests: [] });
      setSurprise(data);
    } finally {
      setSurpriseLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="center-loader">
        <div className="spinner" />
        <span>Loading your travel hub...</span>
      </div>
    );
  }

  return (
    <div className="flex-col gap-5">
      <div className="page-header">
        <div>
          <h1>Welcome back, {user?.name?.split(" ")[0] || "Traveler"}</h1>
          <p>Here is a snapshot of your trips, budget, saved places, and adventures.</p>
        </div>
        <div className="flex gap-2 flex-wrap">
          <Link to="/ai-planner" className="btn btn-accent">
            <Sparkles size={16} /> AI Trip Architect
          </Link>
          <Link to="/trips/new" className="btn btn-primary">
            <Plus size={16} /> Create Trip
          </Link>
        </div>
      </div>

      {invitations.length > 0 && (
        <div className="alert alert-info flex items-center justify-between flex-wrap gap-2">
          <span>
            You have <strong>{invitations.length}</strong> pending group trip invitation(s).
          </span>
          <Link to="/groups" className="btn btn-primary btn-sm">
            Review Invites
          </Link>
        </div>
      )}

      <div className="stat-grid">
        <div className="stat-card">
          <div className="stat-icon"><Luggage size={22} /></div>
          <div>
            <div className="stat-value">{trips.length}</div>
            <div className="stat-label">Active Trips</div>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon" style={{ background: "var(--accent-soft)", color: "var(--accent-hover)" }}>
            <Wallet size={22} />
          </div>
          <div>
            <div className="stat-value">₹{totalSpent.toLocaleString("en-IN")}</div>
            <div className="stat-label">Spent of ₹{totalBudget.toLocaleString("en-IN")}</div>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon" style={{ background: "var(--success-soft)", color: "var(--success)" }}>
            <Heart size={22} />
          </div>
          <div>
            <div className="stat-value">{saved.length}</div>
            <div className="stat-label">Saved Places</div>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon"><BookOpen size={22} /></div>
          <div>
            <div className="stat-value">{memories.length}</div>
            <div className="stat-label">Journal Memories</div>
          </div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3>Your Trips</h3>
            <Link to="/trips" className="text-sm font-semibold" style={{ color: "var(--primary)" }}>
              View all →
            </Link>
          </div>
          {trips.length === 0 ? (
            <div className="empty-state" style={{ padding: "28px 12px" }}>
              <Luggage size={32} />
              <p>No trips yet. Create your first trip or generate one with AI.</p>
              <Link to="/trips/new" className="btn btn-primary btn-sm">Plan a Trip</Link>
            </div>
          ) : (
            <div className="flex-col gap-3">
              {trips.slice(0, 4).map((t) => (
                <Link
                  key={t.id}
                  to={`/trips/${t.id}`}
                  className="card card-hover"
                  style={{ padding: 14, display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12 }}
                >
                  <div>
                    <div className="font-semibold">{t.title}</div>
                    <div className="text-xs text-muted flex items-center gap-2 mt-2">
                      <Calendar size={12} /> {t.start_date} → {t.end_date} ({t.duration_days}d)
                    </div>
                  </div>
                  <div style={{ textAlign: "right" }}>
                    <span className="badge badge-primary">{t.status}</span>
                    <div className="text-xs text-muted mt-2">
                      {t.currency_code} {Number(t.budget).toLocaleString("en-IN")}
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </div>

        <div className="card" style={{ background: "linear-gradient(145deg, #0f4c5c 0%, #1d7874 100%)", color: "#fff" }}>
          <div className="flex items-center justify-between mb-3">
            <h3 style={{ color: "#fff" }}>Adventure & What-If Mode</h3>
            <Dice5 size={22} />
          </div>
          <p className="text-sm" style={{ opacity: 0.88, marginBottom: 18 }}>
            Feeling spontaneous? Let WAYFINDER pick a curated destination from our India catalog with a budget tier.
          </p>
          <button
            onClick={handleSurpriseMe}
            className="btn btn-accent"
            disabled={surpriseLoading}
          >
            <Sparkles size={16} /> {surpriseLoading ? "Rolling destination..." : "Surprise Me"}
          </button>

          {surprise && (
            <div
              className="mt-4"
              style={{
                background: "rgba(255,255,255,0.14)",
                border: "1px solid rgba(255,255,255,0.22)",
                borderRadius: 12,
                padding: 14,
              }}
            >
              <div className="flex items-center justify-between gap-2">
                <strong>{surprise.destination.name}</strong>
                <span className="badge" style={{ background: "rgba(255,255,255,0.22)", color: "#fff" }}>
                  {surprise.destination.category}
                </span>
              </div>
              <div className="text-xs mt-2" style={{ opacity: 0.9 }}>
                {surprise.destination.city_name}, {surprise.destination.state_name} • {surprise.travel_tier} (₹{surprise.estimated_daily_budget}/day)
              </div>
              <p className="text-xs mt-2" style={{ opacity: 0.85 }}>{surprise.destination.description}</p>
              <Link
                to={`/destinations/${surprise.destination.id}`}
                className="btn btn-sm mt-3"
                style={{ background: "#fff", color: "var(--primary)" }}
              >
                Explore Pick <ArrowRight size={13} />
              </Link>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
