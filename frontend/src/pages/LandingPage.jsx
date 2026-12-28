import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Bot,
  CheckCircle2,
  CloudSun,
  Compass,
  Map,
  ShieldCheck,
  Sparkles,
  Users,
  Wallet,
} from "lucide-react";
import { DestinationCard } from "../components/DestinationCard";
import { useAuth } from "../context/AuthContext";
import { api, checkBackendHealth } from "../services/api";

const FEATURES = [
  {
    icon: Sparkles,
    title: "AI Trip Architect",
    desc: "Generate structured, Pydantic-validated day-wise itineraries tailored to your budget, pace, and interests.",
  },
  {
    icon: Map,
    title: "Smart Route Explorer",
    desc: "Visualize stops on interactive OpenStreetMap maps, optimize stop ordering, and inspect distances.",
  },
  {
    icon: Wallet,
    title: "Decimal Budget Engine",
    desc: "Track expenses across 6 categories with exact Decimal math, estimated vs actual comparisons, and group splits.",
  },
  {
    icon: CloudSun,
    title: "Weather-Aware Planning",
    desc: "Check 7-day forecasts, rain alerts, and smart indoor/outdoor activity advisories powered by Open-Meteo.",
  },
  {
    icon: Bot,
    title: "AI Travel Assistant",
    desc: "Chat with full trip context for packing checklists, seasonal advice, budget cuts, and destination picks.",
  },
  {
    icon: Users,
    title: "Group Collaboration",
    desc: "Invite friends with owner, editor, or viewer roles, vote on destinations, comment, and split shared costs.",
  },
];

export default function LandingPage() {
  const { isAuthenticated } = useAuth();
  const [featured, setFeatured] = useState([]);
  const [health, setHealth] = useState(null);

  useEffect(() => {
    api.featuredDestinations().then(setFeatured).catch(() => setFeatured([]));
    checkBackendHealth().then(setHealth).catch(() => setHealth({ status: "offline" }));
  }, []);

  return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      <header className="public-nav">
        <div className="public-nav-inner">
          <Link to="/" className="flex items-center gap-3">
            <div className="brand-mark">
              <Compass size={20} />
            </div>
            <div>
              <div className="brand-text">WAYFINDER AI</div>
              <div className="brand-sub">India Edition</div>
            </div>
          </Link>

          <nav className="public-links">
            <a href="#features">Features</a>
            <Link to="/explore">Explore India</Link>
            <Link to="/map">Route Map</Link>
            <Link to="/weather">Weather</Link>
          </nav>

          <div className="flex items-center gap-2">
            {isAuthenticated ? (
              <Link to="/dashboard" className="btn btn-primary btn-sm">
                Open Dashboard <ArrowRight size={15} />
              </Link>
            ) : (
              <>
                <Link to="/login" className="btn btn-ghost btn-sm">
                  Log in
                </Link>
                <Link to="/register" className="btn btn-primary btn-sm">
                  Get Started
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <section className="hero">
        <div className="hero-inner">
          <div>
            <div className="hero-eyebrow">
              <Sparkles size={14} /> Intelligent AI Travel Companion
            </div>
            <h1>Plan smarter trips across India — and beyond.</h1>
            <p className="lead">
              From Rishikesh ghats to Kerala backwaters, WAYFINDER AI unites structured AI itineraries,
              interactive route maps, live weather advisories, exact budget tracking, and group collaboration
              in one cohesive platform.
            </p>
            <div className="flex items-center gap-3 flex-wrap">
              <Link to={isAuthenticated ? "/ai-planner" : "/register"} className="btn btn-accent btn-lg">
                Start Planning Free <ArrowRight size={18} />
              </Link>
              <Link
                to="/explore"
                className="btn btn-lg"
                style={{ background: "rgba(255,255,255,0.14)", color: "#fff", border: "1px solid rgba(255,255,255,0.28)" }}
              >
                Explore Destinations
              </Link>
            </div>
          </div>

          <div className="hero-card">
            <div className="flex items-center justify-between">
              <span className="text-sm font-semibold" style={{ opacity: 0.9 }}>
                Platform Status
              </span>
              <span className="badge" style={{ background: health?.status === "healthy" ? "rgba(16,185,129,0.25)" : "rgba(248,113,113,0.25)", color: "#fff" }}>
                <CheckCircle2 size={12} /> {health?.status === "healthy" ? "API & Database Connected" : "Connecting..."}
              </span>
            </div>
            <div style={{ borderTop: "1px solid rgba(255,255,255,0.15)", paddingTop: 14, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
              <div>
                <div style={{ fontSize: "1.6rem", fontWeight: 800, fontFamily: "var(--font-display)" }}>10</div>
                <div className="text-xs" style={{ opacity: 0.8 }}>Indian States Seeded</div>
              </div>
              <div>
                <div style={{ fontSize: "1.6rem", fontWeight: 800, fontFamily: "var(--font-display)" }}>36+</div>
                <div className="text-xs" style={{ opacity: 0.8 }}>Curated Destinations</div>
              </div>
              <div>
                <div style={{ fontSize: "1.6rem", fontWeight: 800, fontFamily: "var(--font-display)" }}>100%</div>
                <div className="text-xs" style={{ opacity: 0.8 }}>JWT + Argon2 Security</div>
              </div>
              <div>
                <div style={{ fontSize: "1.6rem", fontWeight: 800, fontFamily: "var(--font-display)" }}>Live</div>
                <div className="text-xs" style={{ opacity: 0.8 }}>OSRM & Open-Meteo</div>
              </div>
            </div>
            <div className="flex items-center gap-2 text-xs" style={{ opacity: 0.85, paddingTop: 6 }}>
              <ShieldCheck size={14} /> Built with FastAPI, PostgreSQL, SQLAlchemy 2.x & React 19
            </div>
          </div>
        </div>
      </section>

      <section id="features" style={{ maxWidth: 1200, width: "100%", margin: "0 auto", padding: "72px 24px" }}>
        <div style={{ textAlign: "center", marginBottom: 42 }}>
          <h2 style={{ fontSize: "2rem", fontWeight: 800 }}>Everything you need for the journey</h2>
          <p className="text-muted mt-2">
            Engineered as a real full-stack travel platform — zero mock buttons, real database persistence.
          </p>
        </div>
        <div className="grid-3">
          {FEATURES.map(({ icon: Icon, title, desc }) => (
            <div key={title} className="card card-hover">
              <div className="stat-icon" style={{ marginBottom: 14 }}>
                <Icon size={22} />
              </div>
              <h3 style={{ fontSize: "1.08rem", marginBottom: 6 }}>{title}</h3>
              <p className="text-sm text-muted">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {featured.length > 0 && (
        <section style={{ background: "var(--surface)", borderTop: "1px solid var(--border)", borderBottom: "1px solid var(--border)", padding: "64px 24px" }}>
          <div style={{ maxWidth: 1200, margin: "0 auto" }}>
            <div className="flex items-center justify-between flex-wrap gap-3 mb-4">
              <div>
                <h2 style={{ fontSize: "1.8rem", fontWeight: 800 }}>Featured Destinations</h2>
                <p className="text-muted text-sm mt-2">Loaded live from the WAYFINDER AI destination catalog.</p>
              </div>
              <Link to="/explore" className="btn btn-outline btn-sm">
                View All <ArrowRight size={14} />
              </Link>
            </div>
            <div className="grid-4 mt-4">
              {featured.slice(0, 4).map((d) => (
                <DestinationCard key={d.id} destination={d} />
              ))}
            </div>
          </div>
        </section>
      )}

      <footer style={{ marginTop: "auto", padding: "32px 24px", textAlign: "center", color: "var(--ink-soft)", fontSize: "0.86rem" }}>
        WAYFINDER AI — Intelligent Travel Planning Platform • Built with FastAPI, PostgreSQL, React & Vite
      </footer>
    </div>
  );
}
