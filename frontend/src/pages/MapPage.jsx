import { useEffect, useState } from "react";
import { Navigation, Route } from "lucide-react";
import { LeafletMap } from "../components/LeafletMap";
import { api } from "../services/api";

export default function MapPage() {
  const [destinations, setDestinations] = useState([]);
  const [selectedIds, setSelectedIds] = useState([]);
  const [optimize, setOptimize] = useState(true);
  const [route, setRoute] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.destinations({ page_size: 100 })
      .then((res) => setDestinations(res.items.filter((d) => d.latitude != null && d.longitude != null)))
      .catch(() => {});
  }, []);

  const toggle = (id) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  };

  const handleCalculate = async () => {
    const waypoints = selectedIds
      .map((id) => destinations.find((d) => d.id === id))
      .filter(Boolean)
      .map((d) => ({ name: d.name, latitude: d.latitude, longitude: d.longitude }));
    if (waypoints.length < 2) return;
    setLoading(true);
    try {
      const data = await api.calculateRoute(waypoints, optimize);
      setRoute(data);
    } finally {
      setLoading(false);
    }
  };

  const activeMarkers = selectedIds.length > 0
    ? (route?.waypoints || selectedIds.map((id) => destinations.find((d) => d.id === id)).filter(Boolean))
    : destinations;

  return (
    <div className="flex-col gap-5">
      <div className="page-header">
        <div>
          <h1>Smart Route Explorer</h1>
          <p>Select 2 or more destinations to visualize routes, distances, and optimized stop order via OpenStreetMap & OSRM.</p>
        </div>
        <div className="flex items-center gap-3">
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={optimize} onChange={(e) => setOptimize(e.target.checked)} />
            Optimize order
          </label>
          <button onClick={handleCalculate} className="btn btn-primary" disabled={selectedIds.length < 2 || loading}>
            <Route size={16} /> {loading ? "Calculating..." : "Calculate Route"}
          </button>
        </div>
      </div>

      <div className="grid-2" style={{ gridTemplateColumns: "320px 1fr", alignItems: "start" }}>
        <div className="card" style={{ maxHeight: 540, overflowY: "auto" }}>
          <div className="flex items-center justify-between mb-3">
            <h3>Select Stops ({selectedIds.length})</h3>
            {selectedIds.length > 0 && (
              <button className="btn btn-ghost btn-sm" onClick={() => { setSelectedIds([]); setRoute(null); }}>
                Clear
              </button>
            )}
          </div>
          <div className="flex-col gap-2">
            {destinations.map((d) => {
              const checked = selectedIds.includes(d.id);
              return (
                <label
                  key={d.id}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: 10,
                    padding: "8px 10px",
                    borderRadius: 10,
                    cursor: "pointer",
                    background: checked ? "var(--primary-soft)" : "var(--bg)",
                  }}
                >
                  <input type="checkbox" checked={checked} onChange={() => toggle(d.id)} />
                  <div style={{ minWidth: 0 }}>
                    <div className="font-semibold text-sm">{d.name}</div>
                    <div className="text-xs text-muted">{d.city_name}, {d.state_name}</div>
                  </div>
                </label>
              );
            })}
          </div>
        </div>

        <div className="flex-col gap-4">
          <div className="card" style={{ padding: 12 }}>
            <LeafletMap
              markers={activeMarkers.map((d) => ({
                latitude: d.latitude,
                longitude: d.longitude,
                name: d.name,
                subtitle: d.city_name || "",
              }))}
              routeGeometry={route?.geometry || []}
              height={460}
            />
          </div>

          {route && (
            <div className="card flex-col gap-3">
              {route.message && <div className="alert alert-info">{route.message}</div>}
              <div className="flex items-center justify-between flex-wrap gap-2">
                <h3 className="flex items-center gap-2"><Navigation size={18} /> Route Summary</h3>
                <span className="badge badge-primary">{route.provider}</span>
              </div>
              <div className="stat-grid">
                <div><div className="text-xs text-muted">Total Distance</div><div className="stat-value">{route.total_distance_km} km</div></div>
                <div><div className="text-xs text-muted">Estimated Drive Time</div><div className="stat-value">{Math.round(route.total_duration_minutes / 60 * 10) / 10} hrs</div></div>
              </div>
              {route.legs?.length > 0 && (
                <div className="table-wrap">
                  <table className="data-table">
                    <thead><tr><th>From</th><th>To</th><th>Distance</th><th>Est. Duration</th></tr></thead>
                    <tbody>
                      {route.legs.map((l, i) => (
                        <tr key={i}>
                          <td>{l.from}</td>
                          <td>{l.to}</td>
                          <td>{l.distance_km} km</td>
                          <td>{l.duration_minutes} mins</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
