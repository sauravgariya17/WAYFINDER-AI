import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  AlertTriangle,
  ArrowDown,
  ArrowLeft,
  ArrowUp,
  MapPin,
  Plus,
  Sparkles,
  Trash2,
} from "lucide-react";
import { LeafletMap } from "../components/LeafletMap";
import { api } from "../services/api";

export default function TripDetailPage() {
  const { id } = useParams();
  const [trip, setTrip] = useState(null);
  const [itinerary, setItinerary] = useState(null);
  const [catalog, setCatalog] = useState([]);
  const [route, setRoute] = useState(null);
  const [tab, setTab] = useState("itinerary");
  const [selectedDay, setSelectedDay] = useState(1);
  const [destPick, setDestPick] = useState("");
  const [customStop, setCustomStop] = useState("");
  const [newItem, setNewItem] = useState({
    title: "",
    time_slot: "morning",
    start_time: "09:00",
    duration_minutes: 90,
    location_name: "",
    estimated_cost: "0",
    notes: "",
  });
  const [statusMsg, setStatusMsg] = useState("");
  const [loading, setLoading] = useState(true);

  const loadAll = async () => {
    setLoading(true);
    try {
      const [t, it, cat] = await Promise.all([
        api.trip(id),
        api.getItinerary(id),
        api.destinations({ page_size: 100 }).then((r) => r.items).catch(() => []),
      ]);
      setTrip(t);
      setItinerary(it);
      setCatalog(cat);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, [id]);

  useEffect(() => {
    if (tab === "map" && trip) {
      api.tripRoute(id, false).then(setRoute).catch(() => setRoute(null));
    }
  }, [tab, id, trip]);

  const canEdit = trip && (trip.my_role === "owner" || trip.my_role === "editor");

  const handleAddStop = async () => {
    setStatusMsg("");
    try {
      if (destPick) {
        await api.addTripDestination(id, { destination_id: Number(destPick) });
        setDestPick("");
      } else if (customStop.trim()) {
        await api.addTripDestination(id, { custom_name: customStop.trim() });
        setCustomStop("");
      }
      await loadAll();
      setStatusMsg("Stop added to trip.");
    } catch (e) {
      setStatusMsg(e.message);
    }
  };

  const handleRemoveStop = async (tdId) => {
    await api.removeTripDestination(id, tdId);
    loadAll();
  };

  const handleAddActivity = async (e) => {
    e.preventDefault();
    setStatusMsg("");
    try {
      await api.addItineraryItem(id, selectedDay, {
        ...newItem,
        start_time: newItem.start_time ? `${newItem.start_time}:00` : null,
        duration_minutes: Number(newItem.duration_minutes || 90),
        estimated_cost: Number(newItem.estimated_cost || 0),
      });
      setNewItem({
        title: "",
        time_slot: "morning",
        start_time: "09:00",
        duration_minutes: 90,
        location_name: "",
        estimated_cost: "0",
        notes: "",
      });
      await loadAll();
    } catch (err) {
      setStatusMsg(err.message);
    }
  };

  const handleDeleteItem = async (itemId) => {
    await api.deleteItineraryItem(id, itemId);
    loadAll();
  };

  const moveItem = async (day, idx, delta) => {
    const ids = day.items.map((x) => x.id);
    const target = idx + delta;
    if (target < 0 || target >= ids.length) return;
    [ids[idx], ids[target]] = [ids[target], ids[idx]];
    await api.reorderItinerary(id, day.day_number, ids);
    loadAll();
  };

  if (loading) return <div className="center-loader"><div className="spinner" /></div>;
  if (!trip) return <div className="card empty-state">Trip not found or access denied.</div>;

  const currentDay = itinerary?.days?.find((d) => d.day_number === selectedDay) || itinerary?.days?.[0];

  return (
    <div className="flex-col gap-4">
      <div>
        <Link to="/trips" className="btn btn-ghost btn-sm mb-2">
          <ArrowLeft size={15} /> Back to Trips
        </Link>
        <div className="page-header" style={{ marginBottom: 0 }}>
          <div>
            <div className="flex gap-2 mb-2">
              <span className="badge badge-primary">{trip.status}</span>
              <span className="badge">Role: {trip.my_role}</span>
            </div>
            <h1>{trip.title}</h1>
            <p>{trip.start_date} → {trip.end_date} ({trip.duration_days} days) • {trip.travelers_count} traveler(s)</p>
          </div>
          <div className="flex gap-2 flex-wrap">
            <Link to={`/ai-planner?tripId=${trip.id}`} className="btn btn-accent btn-sm">
              <Sparkles size={15} /> Generate with AI
            </Link>
            <Link to={`/budget?tripId=${trip.id}`} className="btn btn-outline btn-sm">
              Track Budget
            </Link>
          </div>
        </div>
      </div>

      {statusMsg && <div className="alert alert-info">{statusMsg}</div>}

      <div className="stat-grid">
        <div className="stat-card">
          <div>
            <div className="stat-label">Trip Budget</div>
            <div className="stat-value">{trip.currency_code} {Number(trip.budget).toLocaleString("en-IN")}</div>
          </div>
        </div>
        <div className="stat-card">
          <div>
            <div className="stat-label">Estimated Itinerary Cost</div>
            <div className="stat-value">{trip.currency_code} {Number(itinerary?.total_estimated_cost || 0).toLocaleString("en-IN")}</div>
          </div>
        </div>
        <div className="stat-card">
          <div>
            <div className="stat-label">Actual Expenses</div>
            <div className="stat-value">{trip.currency_code} {Number(trip.total_spent).toLocaleString("en-IN")}</div>
          </div>
        </div>
      </div>

      <div className="tabs">
        <button className={`tab-btn ${tab === "itinerary" ? "active" : ""}`} onClick={() => setTab("itinerary")}>
          Itinerary Builder
        </button>
        <button className={`tab-btn ${tab === "stops" ? "active" : ""}`} onClick={() => setTab("stops")}>
          Stops ({trip.destinations.length})
        </button>
        <button className={`tab-btn ${tab === "map" ? "active" : ""}`} onClick={() => setTab("map")}>
          Route Map
        </button>
      </div>

      {tab === "itinerary" && (
        <div className="grid-2" style={{ gridTemplateColumns: "240px 1fr", alignItems: "start" }}>
          <div className="card flex-col gap-2" style={{ padding: 12 }}>
            {itinerary?.days?.map((d) => (
              <button
                key={d.id}
                onClick={() => setSelectedDay(d.day_number)}
                className={`btn ${currentDay?.day_number === d.day_number ? "btn-primary" : "btn-ghost"}`}
                style={{ justifyContent: "space-between", textAlign: "left" }}
              >
                <span>Day {d.day_number}</span>
                <span className="text-xs" style={{ opacity: 0.8 }}>{d.items.length}</span>
              </button>
            ))}
          </div>

          <div className="flex-col gap-4">
            {currentDay?.warnings?.length > 0 && (
              <div className="alert alert-warning flex-col gap-1">
                <strong className="flex items-center gap-2"><AlertTriangle size={16} /> Schedule Warnings</strong>
                {currentDay.warnings.map((w, i) => <span key={i}>{w}</span>)}
              </div>
            )}

            <div className="card">
              <div className="flex items-center justify-between mb-3">
                <div>
                  <h3>{currentDay?.title || `Day ${currentDay?.day_number}`}</h3>
                  <div className="text-xs text-muted">{currentDay?.date} • Est. {trip.currency_code} {Number(currentDay?.day_estimated_cost || 0).toLocaleString("en-IN")}</div>
                </div>
              </div>

              {currentDay?.items?.length === 0 ? (
                <p className="text-muted text-sm">No activities scheduled for this day yet.</p>
              ) : (
                <div className="flex-col gap-3">
                  {currentDay.items.map((item, idx) => (
                    <div key={item.id} style={{ padding: 14, borderRadius: 12, background: "var(--bg)", border: "1px solid var(--border)" }}>
                      <div className="flex items-center justify-between gap-2 flex-wrap">
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className="badge badge-primary">{item.time_slot}</span>
                          {item.start_time && <span className="badge">{item.start_time.slice(0, 5)}</span>}
                          {item.is_ai_generated && <span className="badge badge-accent">AI</span>}
                          <strong>{item.title}</strong>
                        </div>
                        {canEdit && (
                          <div className="flex gap-1">
                            <button onClick={() => moveItem(currentDay, idx, -1)} className="btn btn-ghost btn-sm" disabled={idx === 0}><ArrowUp size={14} /></button>
                            <button onClick={() => moveItem(currentDay, idx, 1)} className="btn btn-ghost btn-sm" disabled={idx === currentDay.items.length - 1}><ArrowDown size={14} /></button>
                            <button onClick={() => handleDeleteItem(item.id)} className="btn btn-ghost btn-sm"><Trash2 size={14} /></button>
                          </div>
                        )}
                      </div>
                      {item.description && <p className="text-sm text-muted mt-2">{item.description}</p>}
                      <div className="flex gap-3 text-xs text-muted mt-2 flex-wrap">
                        {item.location_name && <span><MapPin size={11} /> {item.location_name}</span>}
                        {item.duration_minutes && <span>{item.duration_minutes} min</span>}
                        <span>Est. {item.currency_code} {Number(item.estimated_cost).toLocaleString("en-IN")}</span>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {canEdit && currentDay && (
                <form onSubmit={handleAddActivity} className="flex-col gap-3 mt-4" style={{ borderTop: "1px solid var(--border)", paddingTop: 16 }}>
                  <h4 style={{ fontSize: "0.95rem" }}>Add Activity to Day {currentDay.day_number}</h4>
                  <div className="grid-2">
                    <input className="input" placeholder="Activity title *" value={newItem.title} onChange={(e) => setNewItem({ ...newItem, title: e.target.value })} required />
                    <input className="input" placeholder="Location" value={newItem.location_name} onChange={(e) => setNewItem({ ...newItem, location_name: e.target.value })} />
                  </div>
                  <div className="grid-3">
                    <select className="select" value={newItem.time_slot} onChange={(e) => setNewItem({ ...newItem, time_slot: e.target.value })}>
                      <option value="morning">Morning</option>
                      <option value="afternoon">Afternoon</option>
                      <option value="evening">Evening</option>
                      <option value="night">Night</option>
                    </select>
                    <input type="time" className="input" value={newItem.start_time} onChange={(e) => setNewItem({ ...newItem, start_time: e.target.value })} />
                    <input type="number" className="input" min={15} placeholder="Minutes" value={newItem.duration_minutes} onChange={(e) => setNewItem({ ...newItem, duration_minutes: e.target.value })} />
                  </div>
                  <div className="grid-2">
                    <input type="number" className="input" min={0} step="0.01" placeholder="Estimated Cost" value={newItem.estimated_cost} onChange={(e) => setNewItem({ ...newItem, estimated_cost: e.target.value })} />
                    <input className="input" placeholder="Notes (optional)" value={newItem.notes} onChange={(e) => setNewItem({ ...newItem, notes: e.target.value })} />
                  </div>
                  <div>
                    <button type="submit" className="btn btn-primary btn-sm"><Plus size={15} /> Add Activity</button>
                  </div>
                </form>
              )}
            </div>
          </div>
        </div>
      )}

      {tab === "stops" && (
        <div className="card flex-col gap-4">
          {canEdit && (
            <div className="flex gap-2 flex-wrap">
              <select className="select" style={{ flex: "2 1 220px" }} value={destPick} onChange={(e) => { setDestPick(e.target.value); setCustomStop(""); }}>
                <option value="">Choose from India catalog...</option>
                {catalog.map((d) => (
                  <option key={d.id} value={d.id}>{d.name} ({d.city_name}, {d.state_name})</option>
                ))}
              </select>
              <input className="input" style={{ flex: "1 1 180px" }} placeholder="Or custom stop name" value={customStop} onChange={(e) => { setCustomStop(e.target.value); setDestPick(""); }} />
              <button className="btn btn-primary" onClick={handleAddStop}><Plus size={15} /> Add Stop</button>
            </div>
          )}
          {trip.destinations.length === 0 ? (
            <p className="text-muted text-sm">No stops added yet.</p>
          ) : (
            <div className="flex-col gap-2">
              {trip.destinations.map((td, idx) => (
                <div key={td.id} className="flex items-center justify-between" style={{ padding: 12, background: "var(--bg)", borderRadius: 10 }}>
                  <div>
                    <strong>{idx + 1}. {td.name}</strong>
                    <div className="text-xs text-muted">{[td.city_name, td.state_name, td.category].filter(Boolean).join(" • ")}</div>
                  </div>
                  {canEdit && (
                    <button onClick={() => handleRemoveStop(td.id)} className="btn btn-ghost btn-sm"><Trash2 size={14} /></button>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {tab === "map" && (
        <div className="card flex-col gap-3">
          {route?.message && <div className="alert alert-info">{route.message}</div>}
          <LeafletMap
            markers={trip.destinations.filter((d) => d.latitude != null && d.longitude != null).map((d) => ({
              latitude: d.latitude,
              longitude: d.longitude,
              name: d.name,
              subtitle: d.city_name,
            }))}
            routeGeometry={route?.geometry || []}
          />
          {route?.total_distance_km > 0 && (
            <div className="text-sm text-muted">
              Total Distance: <strong>{route.total_distance_km} km</strong> • Est. Drive Time: <strong>{Math.round(route.total_duration_minutes / 60 * 10) / 10} hrs</strong> ({route.provider})
            </div>
          )}
        </div>
      )}
    </div>
  );
}
