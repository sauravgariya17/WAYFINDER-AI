import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { AlertCircle, ArrowLeft, Save } from "lucide-react";
import { api } from "../services/api";

const todayIso = () => new Date().toISOString().slice(0, 10);
const addDaysIso = (days) => {
  const d = new Date();
  d.setDate(d.getDate() + days);
  return d.toISOString().slice(0, 10);
};

export default function CreateTripPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    title: "",
    description: "",
    origin_city: "Delhi",
    start_date: addDaysIso(7),
    end_date: addDaysIso(10),
    travelers_count: 2,
    budget: "25000",
    currency_code: "INR",
    travel_style: "balanced",
    interests: "heritage, nature, food",
    transportation_preference: "Train / Local Cab",
    accommodation_preference: "Mid-range Boutique",
    dietary_preferences: "",
  });
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const set = (k) => (e) => setForm((prev) => ({ ...prev, [k]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (form.end_date < form.start_date) {
      setError("End date must be on or after start date.");
      return;
    }
    setSaving(true);
    try {
      const trip = await api.createTrip({
        ...form,
        travelers_count: Number(form.travelers_count),
        budget: Number(form.budget || 0),
      });
      navigate(`/trips/${trip.id}`);
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div style={{ maxWidth: 820, margin: "0 auto" }}>
      <Link to="/trips" className="btn btn-ghost btn-sm mb-3">
        <ArrowLeft size={15} /> Back to Trips
      </Link>
      <div className="page-header">
        <div>
          <h1>Create New Trip</h1>
          <p>Set dates, budget, and preferences — then build manually or generate with AI.</p>
        </div>
      </div>

      <div className="card">
        {error && (
          <div className="alert alert-error mb-4">
            <AlertCircle size={17} /> <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="flex-col gap-4">
          <div className="field">
            <label>Trip Title *</label>
            <input className="input" placeholder="e.g., Uttarakhand Mountain Escape" value={form.title} onChange={set("title")} required minLength={2} />
          </div>

          <div className="grid-2">
            <div className="field">
              <label>Starting City</label>
              <input className="input" placeholder="e.g., Delhi" value={form.origin_city} onChange={set("origin_city")} />
            </div>
            <div className="field">
              <label>Travel Style</label>
              <select className="select" value={form.travel_style} onChange={set("travel_style")}>
                <option value="balanced">Balanced</option>
                <option value="budget">Budget Backpacker</option>
                <option value="adventure">Adventure</option>
                <option value="relaxed">Relaxed & Slow</option>
                <option value="luxury">Luxury</option>
                <option value="family">Family Friendly</option>
              </select>
            </div>
          </div>

          <div className="grid-3">
            <div className="field">
              <label>Start Date *</label>
              <input type="date" className="input" value={form.start_date} min={todayIso()} onChange={set("start_date")} required />
            </div>
            <div className="field">
              <label>End Date *</label>
              <input type="date" className="input" value={form.end_date} min={form.start_date} onChange={set("end_date")} required />
            </div>
            <div className="field">
              <label>Travelers</label>
              <input type="number" className="input" min={1} max={50} value={form.travelers_count} onChange={set("travelers_count")} required />
            </div>
          </div>

          <div className="grid-2">
            <div className="field">
              <label>Total Budget</label>
              <input type="number" className="input" min={0} step="0.01" value={form.budget} onChange={set("budget")} />
            </div>
            <div className="field">
              <label>Currency</label>
              <select className="select" value={form.currency_code} onChange={set("currency_code")}>
                <option value="INR">INR (₹)</option>
                <option value="USD">USD ($)</option>
                <option value="EUR">EUR (€)</option>
                <option value="GBP">GBP (£)</option>
              </select>
            </div>
          </div>

          <div className="grid-2">
            <div className="field">
              <label>Preferred Transport</label>
              <input className="input" value={form.transportation_preference} onChange={set("transportation_preference")} />
            </div>
            <div className="field">
              <label>Accommodation Preference</label>
              <input className="input" value={form.accommodation_preference} onChange={set("accommodation_preference")} />
            </div>
          </div>

          <div className="grid-2">
            <div className="field">
              <label>Interests</label>
              <input className="input" placeholder="rafting, temples, photography" value={form.interests} onChange={set("interests")} />
            </div>
            <div className="field">
              <label>Dietary Preferences</label>
              <input className="input" placeholder="Vegetarian, vegan, local food..." value={form.dietary_preferences} onChange={set("dietary_preferences")} />
            </div>
          </div>

          <div className="field">
            <label>Notes / Description</label>
            <textarea className="textarea" placeholder="Any goals or special plans for this trip..." value={form.description} onChange={set("description")} />
          </div>

          <div className="flex justify-between items-center mt-2">
            <Link to="/trips" className="btn btn-outline">Cancel</Link>
            <button type="submit" className="btn btn-primary btn-lg" disabled={saving}>
              <Save size={16} /> {saving ? "Creating..." : "Create Trip"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
