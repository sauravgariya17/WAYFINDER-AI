import { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import {
  BookOpen,
  Bot,
  CloudSun,
  Compass,
  Heart,
  LayoutDashboard,
  LogOut,
  Luggage,
  Map,
  Menu,
  ShieldCheck,
  Sparkles,
  User,
  Users,
  Wallet,
  X,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";

const NAV_GROUPS = [
  {
    title: "Plan",
    items: [
      { to: "/dashboard", icon: LayoutDashboard, label: "Dashboard" },
      { to: "/trips", icon: Luggage, label: "My Trips" },
      { to: "/ai-planner", icon: Sparkles, label: "AI Trip Architect" },
      { to: "/assistant", icon: Bot, label: "AI Assistant" },
    ],
  },
  {
    title: "Discover",
    items: [
      { to: "/explore", icon: Compass, label: "Explore Destinations" },
      { to: "/map", icon: Map, label: "Route Explorer" },
      { to: "/weather", icon: CloudSun, label: "Weather Advisor" },
      { to: "/saved", icon: Heart, label: "Saved Places" },
    ],
  },
  {
    title: "Manage",
    items: [
      { to: "/budget", icon: Wallet, label: "Budget Tracker" },
      { to: "/groups", icon: Users, label: "Group Travel" },
      { to: "/journal", icon: BookOpen, label: "Travel Journal" },
      { to: "/profile", icon: User, label: "Profile & Settings" },
    ],
  },
];

export default function Layout({ children }) {
  const { user, isAdmin, logout } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  return (
    <div className="app-shell">
      <div
        className={`sidebar-overlay ${open ? "open" : ""}`}
        onClick={() => setOpen(false)}
      />
      <aside className={`sidebar ${open ? "open" : ""}`}>
        <div className="sidebar-brand">
          <div className="brand-mark">
            <Compass size={20} />
          </div>
          <div>
            <div className="brand-text">WAYFINDER AI</div>
            <div className="brand-sub">Travel Companion</div>
          </div>
          <button
            className="btn btn-ghost btn-sm mobile-menu-btn"
            style={{ marginLeft: "auto" }}
            onClick={() => setOpen(false)}
            aria-label="Close navigation"
          >
            <X size={18} />
          </button>
        </div>

        <nav className="sidebar-nav">
          {NAV_GROUPS.map((group) => (
            <div key={group.title}>
              <div className="nav-section">{group.title}</div>
              {group.items.map(({ to, icon: Icon, label }) => (
                <NavLink
                  key={to}
                  to={to}
                  className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
                  onClick={() => setOpen(false)}
                >
                  <Icon size={18} />
                  <span>{label}</span>
                </NavLink>
              ))}
            </div>
          ))}
          {isAdmin && (
            <div>
              <div className="nav-section">Admin</div>
              <NavLink
                to="/admin"
                className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
                onClick={() => setOpen(false)}
              >
                <ShieldCheck size={18} />
                <span>Admin Console</span>
              </NavLink>
            </div>
          )}
        </nav>

        <div className="sidebar-footer">
          <div className="flex items-center justify-between gap-2">
            <div style={{ minWidth: 0 }}>
              <div className="font-semibold text-sm" style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                {user?.name || "Traveler"}
              </div>
              <div className="text-xs text-muted" style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                {user?.email}
              </div>
            </div>
            <button
              onClick={handleLogout}
              className="btn btn-ghost btn-sm"
              title="Log out"
              aria-label="Log out"
            >
              <LogOut size={16} />
            </button>
          </div>
        </div>
      </aside>

      <div className="main-area">
        <header className="topbar">
          <div className="flex items-center gap-3">
            <button
              className="btn btn-outline btn-sm mobile-menu-btn"
              onClick={() => setOpen(true)}
              aria-label="Open navigation"
            >
              <Menu size={18} />
            </button>
            <Link to="/explore" className="text-sm text-muted font-semibold">
              India Edition
            </Link>
          </div>
          <div className="flex items-center gap-2">
            <Link to="/trips/new" className="btn btn-primary btn-sm">
              + New Trip
            </Link>
          </div>
        </header>

        <main className="page-content">{children}</main>
      </div>
    </div>
  );
}
