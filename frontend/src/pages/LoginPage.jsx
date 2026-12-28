import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { AlertCircle, Compass, LogIn } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const from = location.state?.from?.pathname || "/dashboard";

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login(email, password);
      navigate(from, { replace: true });
    } catch (err) {
      setError(err.message || "Invalid email or password");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-visual">
        <Link to="/" className="flex items-center gap-3">
          <div className="brand-mark" style={{ background: "rgba(255,255,255,0.18)" }}>
            <Compass size={20} />
          </div>
          <div>
            <div style={{ fontFamily: "var(--font-display)", fontWeight: 800, fontSize: "1.1rem" }}>
              WAYFINDER AI
            </div>
            <div style={{ fontSize: "0.75rem", opacity: 0.78 }}>Travel Companion</div>
          </div>
        </Link>
        <div>
          <h2 style={{ fontSize: "2.1rem", fontWeight: 800, marginBottom: 14 }}>
            Your next unforgettable journey starts here.
          </h2>
          <p style={{ opacity: 0.85, maxWidth: 420 }}>
            Access saved itineraries, track budgets to the exact rupee, check destination weather, and collaborate with your travel crew.
          </p>
        </div>
        <div className="text-xs" style={{ opacity: 0.7 }}>
          Protected by Argon2 password hashing & rotating JWT sessions.
        </div>
      </div>

      <div className="auth-form-wrap">
        <div className="auth-card">
          <h1 style={{ fontSize: "1.65rem", marginBottom: 6 }}>Welcome back</h1>
          <p className="text-muted text-sm mb-4">Sign in to continue planning your trips.</p>

          {error && (
            <div className="alert alert-error mb-4">
              <AlertCircle size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="flex-col gap-4">
            <div className="field">
              <label htmlFor="email">Email address</label>
              <input
                id="email"
                type="email"
                className="input"
                placeholder="you@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>

            <div className="field">
              <label htmlFor="password">Password</label>
              <input
                id="password"
                type="password"
                className="input"
                placeholder="Enter your password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>

            <button type="submit" className="btn btn-primary btn-lg mt-2" disabled={submitting}>
              <LogIn size={17} /> {submitting ? "Signing in..." : "Sign in"}
            </button>
          </form>

          <p className="text-sm text-muted mt-6" style={{ textAlign: "center" }}>
            Don&apos;t have an account?{" "}
            <Link to="/register" className="font-semibold" style={{ color: "var(--primary)" }}>
              Create one
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
