import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { AlertCircle, Compass, UserPlus } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (password !== confirm) {
      setError("Passwords do not match.");
      return;
    }
    if (password.length < 8 || !/[a-zA-Z]/.test(password) || !/\d/.test(password)) {
      setError("Password must be at least 8 characters and include a letter and a number.");
      return;
    }
    setSubmitting(true);
    try {
      await register(name, email, password);
      navigate("/dashboard", { replace: true });
    } catch (err) {
      setError(err.message || "Registration failed");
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
            Build smarter itineraries in minutes.
          </h2>
          <p style={{ opacity: 0.85, maxWidth: 420 }}>
            Create your account to unlock AI itinerary generation, interactive routes, saved destinations, budgets, and your personal travel journal.
          </p>
        </div>
        <div className="text-xs" style={{ opacity: 0.7 }}>
          Your trips remain private by default with strict ownership protection.
        </div>
      </div>

      <div className="auth-form-wrap">
        <div className="auth-card">
          <h1 style={{ fontSize: "1.65rem", marginBottom: 6 }}>Create your account</h1>
          <p className="text-muted text-sm mb-4">Start organizing your travels with WAYFINDER AI.</p>

          {error && (
            <div className="alert alert-error mb-4">
              <AlertCircle size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="flex-col gap-3">
            <div className="field">
              <label htmlFor="name">Full name</label>
              <input
                id="name"
                className="input"
                placeholder="Saurav Gariyal"
                value={name}
                onChange={(e) => setName(e.target.value)}
                required
                minLength={2}
              />
            </div>

            <div className="field">
              <label htmlFor="reg-email">Email address</label>
              <input
                id="reg-email"
                type="email"
                className="input"
                placeholder="you@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>

            <div className="field">
              <label htmlFor="reg-password">Password</label>
              <input
                id="reg-password"
                type="password"
                className="input"
                placeholder="Min 8 chars, letter + number"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>

            <div className="field">
              <label htmlFor="reg-confirm">Confirm password</label>
              <input
                id="reg-confirm"
                type="password"
                className="input"
                placeholder="Re-enter password"
                value={confirm}
                onChange={(e) => setConfirm(e.target.value)}
                required
              />
            </div>

            <button type="submit" className="btn btn-primary btn-lg mt-2" disabled={submitting}>
              <UserPlus size={17} /> {submitting ? "Creating account..." : "Create Account"}
            </button>
          </form>

          <p className="text-sm text-muted mt-6" style={{ textAlign: "center" }}>
            Already have an account?{" "}
            <Link to="/login" className="font-semibold" style={{ color: "var(--primary)" }}>
              Sign in
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
