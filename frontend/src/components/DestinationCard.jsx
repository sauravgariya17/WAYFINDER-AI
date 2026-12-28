import { Link } from "react-router-dom";
import { Clock, Heart, Landmark, MapPin, Mountain, Sparkles, Sun, Trees, Waves } from "lucide-react";

const CATEGORY_THEMES = {
  Heritage: { grad: "linear-gradient(135deg, #7c2d12 0%, #c2410c 100%)", Icon: Landmark },
  Nature: { grad: "linear-gradient(135deg, #134e4a 0%, #0f766e 100%)", Icon: Trees },
  Adventure: { grad: "linear-gradient(135deg, #1e3a8a 0%, #0f4c5c 100%)", Icon: Mountain },
  Spiritual: { grad: "linear-gradient(135deg, #78350f 0%, #b45309 100%)", Icon: Sun },
  Beach: { grad: "linear-gradient(135deg, #0369a1 0%, #0891b2 100%)", Icon: Waves },
  Culture: { grad: "linear-gradient(135deg, #581c87 0%, #9333ea 100%)", Icon: Sparkles },
  "Hidden Gem": { grad: "linear-gradient(135deg, #0f4c5c 0%, #e07a5f 100%)", Icon: Sparkles },
};

export function DestinationCard({ destination, isSaved = false, onToggleSave }) {
  const theme = CATEGORY_THEMES[destination.category] || {
    grad: "linear-gradient(135deg, #0f4c5c 0%, #1d7874 100%)",
    Icon: MapPin,
  };
  const Icon = theme.Icon;

  return (
    <div className="card card-hover" style={{ padding: 0, overflow: "hidden", display: "flex", flexDirection: "column" }}>
      <Link to={`/destinations/${destination.id}`} className="dest-cover" style={{ background: theme.grad }}>
        {destination.image_url && <img src={destination.image_url} alt={destination.name} loading="lazy" />}
        <div className="flex flex-col gap-2" style={{ alignItems: "flex-start" }}>
          <div className="flex gap-2 flex-wrap">
            <span className="badge" style={{ background: "rgba(255,255,255,0.22)", color: "#fff", backdropFilter: "blur(6px)" }}>
              <Icon size={12} /> {destination.category}
            </span>
            {destination.is_hidden_gem && (
              <span className="badge" style={{ background: "rgba(224,122,95,0.9)", color: "#fff" }}>
                Hidden Gem
              </span>
            )}
          </div>
          <h3 style={{ fontSize: "1.1rem", color: "#fff" }}>{destination.name}</h3>
        </div>
        {onToggleSave && (
          <button
            type="button"
            className="btn btn-sm"
            style={{
              background: isSaved ? "#e07a5f" : "rgba(255,255,255,0.22)",
              color: "#fff",
              borderRadius: "50%",
              padding: 8,
              backdropFilter: "blur(6px)",
            }}
            onClick={(e) => {
              e.preventDefault();
              onToggleSave(destination);
            }}
            aria-label={isSaved ? "Remove from saved" : "Save destination"}
          >
            <Heart size={15} fill={isSaved ? "#fff" : "none"} />
          </button>
        )}
      </Link>

      <div style={{ padding: "14px 16px", display: "flex", flexDirection: "column", gap: 8, flex: 1 }}>
        <div className="flex items-center gap-2 text-xs text-muted">
          <MapPin size={13} />
          <span>
            {[destination.city_name, destination.state_name].filter(Boolean).join(", ") || "India"}
          </span>
        </div>
        <p className="text-sm text-muted" style={{ flex: 1 }}>
          {destination.description
            ? destination.description.length > 95
              ? `${destination.description.slice(0, 95)}…`
              : destination.description
            : "Explore this curated destination in WAYFINDER AI."}
        </p>
        <div className="flex items-center justify-between pt-2" style={{ borderTop: "1px solid var(--border)", paddingTop: 10 }}>
          <span className="flex items-center gap-2 text-xs text-muted">
            <Clock size={12} />
            {destination.estimated_duration_minutes
              ? `${Math.round(destination.estimated_duration_minutes / 60 * 10) / 10} hrs`
              : "Flexible"}
          </span>
          <Link to={`/destinations/${destination.id}`} className="text-xs font-semibold" style={{ color: "var(--primary)" }}>
            View details →
          </Link>
        </div>
      </div>
    </div>
  );
}
