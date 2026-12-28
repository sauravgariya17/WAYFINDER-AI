import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  Calendar,
  Clock,
  CloudSun,
  Heart,
  MapPin,
  Plus,
  Star,
  Trash2,
} from "lucide-react";
import { LeafletMap } from "../components/LeafletMap";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

export default function DestinationDetailPage() {
  const { id } = useParams();
  const { isAuthenticated, user } = useAuth();
  const [dest, setDest] = useState(null);
  const [nearby, setNearby] = useState([]);
  const [weather, setWeather] = useState(null);
  const [reviewData, setReviewData] = useState({ average_rating: 0, total_reviews: 0, reviews: [] });
  const [trips, setTrips] = useState([]);
  const [selectedTripId, setSelectedTripId] = useState("");
  const [isSaved, setIsSaved] = useState(false);
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState("");
  const [feedback, setFeedback] = useState("");
  const [loading, setLoading] = useState(true);

  const loadAll = async () => {
    setLoading(true);
    try {
      const [d, nb, rev] = await Promise.all([
        api.destination(id),
        api.nearbyDestinations(id).catch(() => []),
        api.destinationReviews(id).catch(() => ({ average_rating: 0, total_reviews: 0, reviews: [] })),
      ]);
      setDest(d);
      setNearby(nb);
      setReviewData(rev);
      if (d.latitude != null && d.longitude != null) {
        api.weather({ destination_id: d.id }).then(setWeather).catch(() => setWeather(null));
      }
      if (isAuthenticated) {
        api.trips().then(setTrips).catch(() => {});
        api.savedDestinations()
          .then((rows) => setIsSaved(rows.some((r) => r.destination_id === d.id)))
          .catch(() => {});
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, [id, isAuthenticated]);

  const toggleSave = async () => {
    if (!isAuthenticated) return;
    if (isSaved) {
      await api.unsaveDestination(dest.id);
      setIsSaved(false);
    } else {
      await api.saveDestination(dest.id);
      setIsSaved(true);
    }
  };

  const addToTrip = async () => {
    if (!selectedTripId) return;
    setFeedback("");
    try {
      await api.addTripDestination(selectedTripId, { destination_id: dest.id });
      setFeedback("Added to trip successfully!");
    } catch (err) {
      setFeedback(err.message);
    }
  };

  const submitReview = async (e) => {
    e.preventDefault();
    try {
      await api.createReview({ destination_id: dest.id, rating: Number(rating), comment });
      setComment("");
      const rev = await api.destinationReviews(dest.id);
      setReviewData(rev);
    } catch (err) {
      setFeedback(err.message);
    }
  };

  const deleteReview = async (revId) => {
    await api.deleteReview(revId);
    const rev = await api.destinationReviews(dest.id);
    setReviewData(rev);
  };

  if (loading) {
    return (
      <div className="center-loader">
        <div className="spinner" />
      </div>
    );
  }
  if (!dest) {
    return (
      <div className="card empty-state">
        <h2>Destination not found</h2>
        <Link to="/explore" className="btn btn-primary btn-sm">Back to Explore</Link>
      </div>
    );
  }

  return (
    <div className="flex-col gap-5">
      <div>
        <Link to="/explore" className="btn btn-ghost btn-sm mb-3">
          <ArrowLeft size={15} /> Back to Explore
        </Link>
        <div className="page-header" style={{ marginBottom: 0 }}>
          <div>
            <div className="flex gap-2 flex-wrap mb-2">
              <span className="badge badge-primary">{dest.category}</span>
              {dest.is_featured && <span className="badge badge-success">Featured</span>}
              {dest.is_hidden_gem && <span className="badge badge-accent">Hidden Gem</span>}
            </div>
            <h1>{dest.name}</h1>
            <p className="flex items-center gap-2">
              <MapPin size={15} /> {[dest.city_name, dest.state_name, dest.country_name].filter(Boolean).join(", ")}
            </p>
          </div>
          {isAuthenticated && (
            <button onClick={toggleSave} className={`btn ${isSaved ? "btn-accent" : "btn-outline"}`}>
              <Heart size={16} fill={isSaved ? "#fff" : "none"} /> {isSaved ? "Saved" : "Save Place"}
            </button>
          )}
        </div>
      </div>

      {feedback && <div className="alert alert-info">{feedback}</div>}

      <div className="grid-2">
        <div className="flex-col gap-4">
          <div className="card">
            <h3 className="mb-3">Overview</h3>
            <p className="text-muted">{dest.description || "Curated destination entry."}</p>
            <div className="grid-2 mt-4" style={{ gap: 12 }}>
              <div className="text-sm">
                <div className="text-xs text-muted">Suggested Duration</div>
                <strong className="flex items-center gap-2 mt-1">
                  <Clock size={14} /> {dest.estimated_duration_minutes ? `${dest.estimated_duration_minutes} mins` : "Flexible"}
                </strong>
              </div>
              <div className="text-sm">
                <div className="text-xs text-muted">Best Season</div>
                <strong className="flex items-center gap-2 mt-1">
                  <Calendar size={14} /> {dest.best_season || "Year-round"}
                </strong>
              </div>
              <div className="text-sm">
                <div className="text-xs text-muted">Entry Fee</div>
                <strong>
                  {dest.entry_fee == null
                    ? "Check locally"
                    : Number(dest.entry_fee) === 0
                    ? "Free Entry"
                    : `${dest.currency_code} ${dest.entry_fee}`}
                </strong>
              </div>
              <div className="text-sm">
                <div className="text-xs text-muted">Rating</div>
                <strong className="flex items-center gap-1 mt-1">
                  <Star size={14} fill="#f59e0b" color="#f59e0b" /> {reviewData.average_rating || "New"} ({reviewData.total_reviews})
                </strong>
              </div>
            </div>
            {dest.opening_hours && (
              <div className="text-xs text-muted mt-3">
                Typical Hours: <strong>{dest.opening_hours}</strong> (verify locally before visiting)
              </div>
            )}
          </div>

          {isAuthenticated && trips.length > 0 && (
            <div className="card">
              <h3 className="mb-3">Add to a Trip</h3>
              <div className="flex gap-2">
                <select className="select" value={selectedTripId} onChange={(e) => setSelectedTripId(e.target.value)}>
                  <option value="">Select a trip...</option>
                  {trips.map((t) => (
                    <option key={t.id} value={t.id}>{t.title}</option>
                  ))}
                </select>
                <button className="btn btn-primary" onClick={addToTrip} disabled={!selectedTripId}>
                  <Plus size={16} /> Add
                </button>
              </div>
            </div>
          )}

          {weather?.available && weather.current && (
            <div className="card" style={{ background: "var(--primary-soft)", borderColor: "#b6dce4" }}>
              <div className="flex items-center justify-between mb-2">
                <h3 className="flex items-center gap-2"><CloudSun size={18} /> Live Weather</h3>
                <span className="badge badge-primary">{weather.provider}</span>
              </div>
              <div style={{ fontSize: "1.6rem", fontWeight: 800, color: "var(--primary)" }}>
                {weather.current.temperature_c}°C — {weather.current.condition}
              </div>
              <div className="text-xs text-muted mt-2">
                Humidity: {weather.current.humidity_percent}% • Wind: {weather.current.wind_kmh} km/h
              </div>
              {weather.advisory?.suggestions?.[0] && (
                <p className="text-sm mt-2">{weather.advisory.suggestions[0]}</p>
              )}
            </div>
          )}
        </div>

        <div className="flex-col gap-4">
          {dest.latitude != null && dest.longitude != null && (
            <div className="card" style={{ padding: 14 }}>
              <h3 className="mb-3" style={{ padding: "0 6px" }}>Location Map</h3>
              <LeafletMap
                markers={[{ latitude: dest.latitude, longitude: dest.longitude, name: dest.name, subtitle: dest.city_name }]}
                height={300}
              />
            </div>
          )}

          {nearby.length > 0 && (
            <div className="card">
              <h3 className="mb-3">Nearby Attractions</h3>
              <div className="flex-col gap-2">
                {nearby.map((n) => (
                  <Link
                    key={n.id}
                    to={`/destinations/${n.id}`}
                    className="flex items-center justify-between card card-hover"
                    style={{ padding: "10px 14px" }}
                  >
                    <div>
                      <div className="font-semibold text-sm">{n.name}</div>
                      <div className="text-xs text-muted">{n.city_name} • {n.category}</div>
                    </div>
                    <span className="badge">{n.distance_km} km</span>
                  </Link>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="card">
        <h3 className="mb-4">Traveler Reviews ({reviewData.total_reviews})</h3>
        {isAuthenticated && (
          <form onSubmit={submitReview} className="flex-col gap-3 mb-4" style={{ paddingBottom: 18, borderBottom: "1px solid var(--border)" }}>
            <div className="flex items-center gap-3 flex-wrap">
              <label className="text-sm font-semibold">Your Rating:</label>
              <select className="select" style={{ width: 120 }} value={rating} onChange={(e) => setRating(e.target.value)}>
                {[5, 4, 3, 2, 1].map((r) => (
                  <option key={r} value={r}>{r} Star{r > 1 ? "s" : ""}</option>
                ))}
              </select>
            </div>
            <textarea
              className="textarea"
              placeholder="Share tips, best timing, or highlights from your visit..."
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              required
              minLength={5}
            />
            <div>
              <button type="submit" className="btn btn-primary btn-sm">Post Review</button>
            </div>
          </form>
        )}

        {reviewData.reviews.length === 0 ? (
          <p className="text-muted text-sm">No reviews yet. Be the first traveler to share an honest tip!</p>
        ) : (
          <div className="flex-col gap-3">
            {reviewData.reviews.map((r) => (
              <div key={r.id} style={{ padding: 14, borderRadius: 12, background: "var(--bg)" }}>
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <strong className="text-sm">{r.user_name}</strong>
                    <span className="badge badge-warning">★ {r.rating}/5</span>
                  </div>
                  {(user?.id === r.user_id || user?.role === "admin") && (
                    <button onClick={() => deleteReview(r.id)} className="btn btn-ghost btn-sm">
                      <Trash2 size={14} />
                    </button>
                  )}
                </div>
                <p className="text-sm mt-2">{r.comment}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
