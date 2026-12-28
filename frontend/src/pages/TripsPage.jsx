import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Calendar, Copy, Luggage, Plus, Trash2, Users } from "lucide-react";
import { api } from "../services/api";

export default function TripsPage() {
  const [trips, setTrips] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = () => {
    setLoading(true);
    api.trips()
      .then(setTrips)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleDuplicate = async (id) => {
    await api.duplicateTrip(id);
    load();
  };

  const handleDelete = async (id, title) => {
    if (!window.confirm(`Delete "${title}"? This removes its itinerary and expenses.`)) return;
    await api.deleteTrip(id);
    load();
  };

  if (loading) return <div className="center-loader"><div className="spinner" /></div>;

  return (
    <div className="flex-col gap-5">
      <div className="page-header">
        <div>
          <h1>My Trips</h1>
          <p>Manage personal and shared itineraries with strict ownership controls.</p>
        </div>
        <Link to="/trips/new" className="btn btn-primary">
          <Plus size={16} /> New Trip
        </Link>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {trips.length === 0 ? (
        <div className="card empty-state">
          <Luggage size={40} />
          <h3>No trips planned yet</h3>
          <p>Create a manual trip or jump into the AI Trip Architect to draft one in seconds.</p>
          <div className="flex gap-2">
            <Link to="/trips/new" className="btn btn-primary btn-sm">Create Trip</Link>
            <Link to="/ai-planner" className="btn btn-accent btn-sm">AI Trip Architect</Link>
          </div>
        </div>
      ) : (
        <div className="grid-3">
          {trips.map((t) => (
            <div key={t.id} className="card card-hover flex-col gap-3">
              <div className="flex items-center justify-between gap-2">
                <span className="badge badge-primary">{t.status}</span>
                <span className="badge">{t.my_role}</span>
              </div>
              <Link to={`/trips/${t.id}`}>
                <h3 style={{ fontSize: "1.15rem" }}>{t.title}</h3>
              </Link>
              <div className="text-sm text-muted flex items-center gap-2">
                <Calendar size={14} /> {t.start_date} → {t.end_date} ({t.duration_days} days)
              </div>
              <div className="text-sm text-muted flex items-center gap-2">
                <Users size={14} /> {t.travelers_count} traveler(s) • {t.travel_style}
              </div>
              <div style={{ borderTop: "1px solid var(--border)", paddingTop: 12, marginTop: "auto" }} className="flex items-center justify-between text-sm">
                <div>
                  <div className="text-xs text-muted">Spent / Budget</div>
                  <strong>
                    {t.currency_code} {Number(t.total_spent).toLocaleString("en-IN")} / {Number(t.budget).toLocaleString("en-IN")}
                  </strong>
                </div>
                <div className="flex gap-1">
                  <Link to={`/trips/${t.id}`} className="btn btn-outline btn-sm">Open</Link>
                  <button onClick={() => handleDuplicate(t.id)} className="btn btn-ghost btn-sm" title="Duplicate trip">
                    <Copy size={14} />
                  </button>
                  {t.my_role === "owner" && (
                    <button onClick={() => handleDelete(t.id, t.title)} className="btn btn-ghost btn-sm" title="Delete trip">
                      <Trash2 size={14} />
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
