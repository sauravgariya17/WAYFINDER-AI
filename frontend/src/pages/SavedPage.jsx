import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Heart, MapPin, Trash2 } from "lucide-react";
import { api } from "../services/api";

export default function SavedPage() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    api.savedDestinations()
      .then(setItems)
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const remove = async (destId) => {
    await api.unsaveDestination(destId);
    load();
  };

  if (loading) return <div className="center-loader"><div className="spinner" /></div>;

  return (
    <div className="flex-col gap-5">
      <div className="page-header">
        <div>
          <h1>Saved Destinations</h1>
          <p>Your personal travel wishlist ready to add into any trip.</p>
        </div>
        <Link to="/explore" className="btn btn-primary btn-sm">Explore More</Link>
      </div>

      {items.length === 0 ? (
        <div className="card empty-state">
          <Heart size={38} />
          <h3>No saved places yet</h3>
          <p>Tap the heart icon while exploring destinations to bookmark your favorites.</p>
          <Link to="/explore" className="btn btn-outline btn-sm">Browse Catalog</Link>
        </div>
      ) : (
        <div className="grid-3">
          {items.map((item) => (
            <div key={item.id} className="card card-hover flex-col gap-3">
              <div className="flex items-center justify-between">
                <span className="badge badge-primary">{item.category}</span>
                <button onClick={() => remove(item.destination_id)} className="btn btn-ghost btn-sm" title="Remove">
                  <Trash2 size={14} />
                </button>
              </div>
              <Link to={`/destinations/${item.destination_id}`}>
                <h3>{item.destination_name}</h3>
              </Link>
              <div className="text-sm text-muted flex items-center gap-2">
                <MapPin size={13} /> {[item.city_name, item.state_name].filter(Boolean).join(", ")}
              </div>
              <Link to={`/destinations/${item.destination_id}`} className="text-xs font-semibold mt-auto" style={{ color: "var(--primary)" }}>
                View details →
              </Link>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
