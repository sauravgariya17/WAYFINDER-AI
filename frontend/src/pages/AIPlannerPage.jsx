import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { AlertCircle, CheckCircle2, Sparkles } from "lucide-react";
import { api } from "../services/api";

const addDays = (n) => {
  const d = new Date();
  d.setDate(d.getDate() + n);
  return d.toISOString().slice(0, 10);
};

export default function AIPlannerPage() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const initialTripId = params.get("tripId") || "";

  const [trips, setTrips] = useState([]);
  const [form, setForm] = useState({
    origin_city: "Delhi",
    destinationsText: "Rishikesh",
    start_date: addDays(7),
    end_date: addDays(9),
    travelers_count: 2,
    budget: "20000",
    travel_style: "balanced",
    interestsText: "adventure, temples, local food",
    transportation_preference: "Train",
    accommodation_preference: "Boutique stay",
    dietary_preferences: "",
    apply_to_trip_id: initialTripId,
  });
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [savedNotice, setSavedNotice] = useState("");

  useEffect(() => {
    api.trips().then(setTrips).catch(() => {});
  }, []);

  const set = (k) => (e) => setForm((p) => ({ ...p, [k]: e.target.value }));

  const handleGenerate = async (e) => {
    e.preventDefault();
    setError("");
    setSavedNotice("");
    setLoading(true);
    try {
      const destinations = form.destinationsText.split(",").map((s) => s.trim()).filter(Boolean);
      const interests = form.interestsText.split(",").map((s) => s.trim()).filter(Boolean);
      const data = await api.generateItinerary({
        origin_city: form.origin_city,
        destinations,
        start_date: form.start_date,
        end_date: form.end_date,
        travelers_count: Number(form.travelers_count),
        budget: Number(form.budget),
        travel_style: form.travel_style,
        interests,
        transportation_preference: form.transportation_preference || null,
        accommodation_preference: form.accommodation_preference || null,
        dietary_preferences: form.dietary_preferences || null,
        apply_to_trip_id: form.apply_to_trip_id ? Number(form.apply_to_trip_id) : null,
      });
      setPlan(data);
      if (form.apply_to_trip_id) {
        setSavedNotice("Itinerary saved directly into your selected trip!");
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleSaveAsNewTrip = async () => {
    if (!plan) return;
    const trip = await api.createTrip({
      title: plan.title.slice(0, 140),
      origin_city: form.origin_city,
      start_date: form.start_date,
      end_date: form.end_date,
      travelers_count: Number(form.travelers_count),
      budget: Number(form.budget),
      travel_style: form.travel_style,
    });
    await api.generateItinerary({
      origin_city: form.origin_city,
      destinations: form.destinationsText.split(",").map((s) => s.trim()).filter(Boolean),
      start_date: form.start_date,
      end_date: form.end_date,
      travelers_count: Number(form.travelers_count),
      budget: Number(form.budget),
      travel_style: form.travel_style,
      interests: form.interestsText.split(",").map((s) => s.trim()).filter(Boolean),
      apply_to_trip_id: trip.id,
    });
    navigate(`/trips/${trip.id}`);
  };

  return (
    <div className="flex-col gap-5">
      <div className="page-header">
        <div>
          <h1>AI Trip Architect</h1>
          <p>Structured JSON itineraries validated with Pydantic — backed by Gemini/OpenAI or our catalog-grounded smart planner.</p>
        </div>
      </div>

      <div className="grid-2" style={{ gridTemplateColumns: "380px 1fr", alignItems: "start" }}>
        <form onSubmit={handleGenerate} className="card flex-col gap-3">
          {error && <div className="alert alert-error"><AlertCircle size={16} /><span>{error}</span></div>}
          {savedNotice && <div className="alert alert-success"><CheckCircle2 size={16} /><span>{savedNotice}</span></div>}

          <div className="field">
            <label>Starting City</label>
            <input className="input" value={form.origin_city} onChange={set("origin_city")} required />
          </div>
          <div className="field">
            <label>Destination(s) (comma-separated)</label>
            <input className="input" placeholder="e.g., Jaipur, Udaipur" value={form.destinationsText} onChange={set("destinationsText")} required />
          </div>
          <div className="grid-2">
            <div className="field">
              <label>Start Date</label>
              <input type="date" className="input" value={form.start_date} onChange={set("start_date")} required />
            </div>
            <div className="field">
              <label>End Date</label>
              <input type="date" className="input" value={form.end_date} min={form.start_date} onChange={set("end_date")} required />
            </div>
          </div>
          <div className="grid-2">
            <div className="field">
              <label>Travelers</label>
              <input type="number" className="input" min={1} max={30} value={form.travelers_count} onChange={set("travelers_count")} />
            </div>
            <div className="field">
              <label>Budget (INR)</label>
              <input type="number" className="input" min={500} value={form.budget} onChange={set("budget")} />
            </div>
          </div>
          <div className="field">
            <label>Travel Style</label>
            <select className="select" value={form.travel_style} onChange={set("travel_style")}>
              <option value="balanced">Balanced</option>
              <option value="budget">Budget</option>
              <option value="adventure">Adventure</option>
              <option value="relaxed">Relaxed</option>
              <option value="cultural">Cultural</option>
              <option value="luxury">Luxury</option>
            </select>
          </div>
          <div className="field">
            <label>Interests</label>
            <input className="input" value={form.interestsText} onChange={set("interestsText")} />
          </div>
          <div className="field">
            <label>Apply Directly to Trip (Optional)</label>
            <select className="select" value={form.apply_to_trip_id} onChange={set("apply_to_trip_id")}>
              <option value="">Preview only</option>
              {trips.map((t) => <option key={t.id} value={t.id}>{t.title}</option>)}
            </select>
          </div>
          <button type="submit" className="btn btn-accent btn-lg mt-2" disabled={loading}>
            <Sparkles size={17} /> {loading ? "Designing Itinerary..." : "Generate Itinerary"}
          </button>
        </form>

        <div className="flex-col gap-4">
          {!plan ? (
            <div className="card empty-state" style={{ minHeight: 360 }}>
              <Sparkles size={38} />
              <h3>Ready to architect your trip</h3>
              <p>Fill out your preferences and click Generate Itinerary to receive a day-wise plan, budget breakdown, food ideas, and travel tips.</p>
            </div>
          ) : (
            <>
              <div className="card">
                <div className="flex items-center justify-between flex-wrap gap-2 mb-2">
                  <h2>{plan.title}</h2>
                  <span className={`badge ${plan.is_live_llm ? "badge-success" : "badge-primary"}`}>
                    {plan.is_live_llm ? `Live LLM: ${plan.provider}` : "Smart Catalog Planner"}
                  </span>
                </div>
                <p className="text-sm text-muted">{plan.overview}</p>
                {!form.apply_to_trip_id && (
                  <button onClick={handleSaveAsNewTrip} className="btn btn-primary btn-sm mt-3">
                    Save as New Trip
                  </button>
                )}
              </div>

              <div className="card">
                <h3 className="mb-3">Estimated Budget Breakdown ({plan.currency_code})</h3>
                <div className="stat-grid">
                  <div><div className="text-xs text-muted">Transport</div><strong>₹{Number(plan.budget_breakdown.transportation).toLocaleString("en-IN")}</strong></div>
                  <div><div className="text-xs text-muted">Stay</div><strong>₹{Number(plan.budget_breakdown.accommodation).toLocaleString("en-IN")}</strong></div>
                  <div><div className="text-xs text-muted">Food</div><strong>₹{Number(plan.budget_breakdown.food).toLocaleString("en-IN")}</strong></div>
                  <div><div className="text-xs text-muted">Activities</div><strong>₹{Number(plan.budget_breakdown.activities).toLocaleString("en-IN")}</strong></div>
                  <div><div className="text-xs text-muted">Misc</div><strong>₹{Number(plan.budget_breakdown.miscellaneous).toLocaleString("en-IN")}</strong></div>
                </div>
                <p className="text-xs text-muted mt-3">{plan.budget_breakdown.disclaimer}</p>
              </div>

              {plan.days.map((d) => (
                <div key={d.day_number} className="card">
                  <h3 className="mb-1">{d.title}</h3>
                  <p className="text-xs text-muted mb-3">{d.summary}</p>
                  <div className="flex-col gap-3">
                    {d.activities.map((a, idx) => (
                      <div key={idx} style={{ padding: 12, background: "var(--bg)", borderRadius: 10 }}>
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className="badge badge-primary">{a.time_slot}</span>
                          {a.start_time && <span className="badge">{a.start_time}</span>}
                          <strong>{a.title}</strong>
                        </div>
                        <p className="text-sm text-muted mt-2">{a.description}</p>
                        <div className="text-xs text-muted mt-1">
                          {a.duration_minutes} mins • Est. ₹{Number(a.estimated_cost_inr).toLocaleString("en-IN")}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              ))}

              <div className="grid-2">
                <div className="card">
                  <h4 className="mb-2">Travel Tips</h4>
                  <ul style={{ margin: 0, paddingLeft: 18, fontSize: "0.88rem", color: "var(--ink-muted)" }}>
                    {plan.travel_tips.map((t, i) => <li key={i} style={{ marginBottom: 6 }}>{t}</li>)}
                  </ul>
                </div>
                <div className="card">
                  <h4 className="mb-2">Alternative Plans</h4>
                  <ul style={{ margin: 0, paddingLeft: 18, fontSize: "0.88rem", color: "var(--ink-muted)" }}>
                    {plan.alternative_plans.map((t, i) => <li key={i} style={{ marginBottom: 6 }}>{t}</li>)}
                  </ul>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
