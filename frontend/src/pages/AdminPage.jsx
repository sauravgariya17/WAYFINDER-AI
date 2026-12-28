import { useEffect, useState } from "react";
import { ShieldCheck } from "lucide-react";
import { api } from "../services/api";

export default function AdminPage() {
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [reviews, setReviews] = useState([]);
  const [reports, setReports] = useState([]);
  const [tab, setTab] = useState("overview");

  const loadAll = async () => {
    const [st, u, rev, rep] = await Promise.all([
      api.adminStats(),
      api.adminUsers(),
      api.adminReviews(),
      api.adminReports(),
    ]);
    setStats(st);
    setUsers(u);
    setReviews(rev);
    setReports(rep);
  };

  useEffect(() => {
    loadAll();
  }, []);

  const toggleUserActive = async (u) => {
    await api.adminUpdateUser(u.id, { is_active: !u.is_active });
    loadAll();
  };

  const moderateReview = async (id, status) => {
    await api.adminModerateReview(id, status);
    loadAll();
  };

  const resolveReport = async (id, status) => {
    await api.adminUpdateReport(id, { status });
    loadAll();
  };

  return (
    <div className="flex-col gap-5">
      <div className="page-header">
        <div>
          <h1 className="flex items-center gap-2"><ShieldCheck size={24} /> Admin Console</h1>
          <p>Protected backend-verified management for users, destinations, reviews, and reports.</p>
        </div>
      </div>

      <div className="tabs">
        {["overview", "users", "reviews", "reports"].map((t) => (
          <button key={t} className={`tab-btn ${tab === t ? "active" : ""}`} onClick={() => setTab(t)}>
            {t.charAt(0).toUpperCase() + t.slice(1)}
          </button>
        ))}
      </div>

      {tab === "overview" && stats && (
        <div className="stat-grid">
          <div className="stat-card"><div><div className="stat-label">Total Users</div><div className="stat-value">{stats.total_users}</div></div></div>
          <div className="stat-card"><div><div className="stat-label">States / Cities</div><div className="stat-value">{stats.total_states} / {stats.total_cities}</div></div></div>
          <div className="stat-card"><div><div className="stat-label">Destinations</div><div className="stat-value">{stats.total_destinations}</div></div></div>
          <div className="stat-card"><div><div className="stat-label">Featured</div><div className="stat-value">{stats.featured_destinations}</div></div></div>
          <div className="stat-card"><div><div className="stat-label">Total Trips</div><div className="stat-value">{stats.total_trips}</div></div></div>
          <div className="stat-card"><div><div className="stat-label">Reviews</div><div className="stat-value">{stats.total_reviews}</div></div></div>
          <div className="stat-card"><div><div className="stat-label">Open Reports</div><div className="stat-value">{stats.open_reports}</div></div></div>
          <div className="stat-card"><div><div className="stat-label">Journal Memories</div><div className="stat-value">{stats.total_memories}</div></div></div>
        </div>
      )}

      {tab === "users" && (
        <div className="card table-wrap">
          <table className="data-table">
            <thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Status</th><th>Action</th></tr></thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id}>
                  <td>{u.name}</td>
                  <td>{u.email}</td>
                  <td><span className="badge badge-primary">{u.role}</span></td>
                  <td><span className={`badge ${u.is_active ? "badge-success" : "badge-danger"}`}>{u.is_active ? "Active" : "Inactive"}</span></td>
                  <td>
                    <button onClick={() => toggleUserActive(u)} className="btn btn-outline btn-sm">
                      {u.is_active ? "Deactivate" : "Reactivate"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === "reviews" && (
        <div className="card table-wrap">
          <table className="data-table">
            <thead><tr><th>User</th><th>Rating</th><th>Comment</th><th>Status</th><th>Moderate</th></tr></thead>
            <tbody>
              {reviews.map((r) => (
                <tr key={r.id}>
                  <td>{r.user_name}</td>
                  <td>★ {r.rating}</td>
                  <td>{r.comment}</td>
                  <td><span className="badge">{r.status}</span></td>
                  <td className="flex gap-1">
                    <button onClick={() => moderateReview(r.id, "approved")} className="btn btn-outline btn-sm">Approve</button>
                    <button onClick={() => moderateReview(r.id, "rejected")} className="btn btn-danger btn-sm">Reject</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === "reports" && (
        <div className="card table-wrap">
          {reports.length === 0 ? (
            <p className="text-muted text-sm">No reports submitted.</p>
          ) : (
            <table className="data-table">
              <thead><tr><th>Target</th><th>Reason</th><th>Status</th><th>Action</th></tr></thead>
              <tbody>
                {reports.map((rep) => (
                  <tr key={rep.id}>
                    <td>{rep.target_type} #{rep.target_id}</td>
                    <td>{rep.reason}</td>
                    <td><span className="badge">{rep.status}</span></td>
                    <td className="flex gap-1">
                      <button onClick={() => resolveReport(rep.id, "resolved")} className="btn btn-primary btn-sm">Resolve</button>
                      <button onClick={() => resolveReport(rep.id, "dismissed")} className="btn btn-outline btn-sm">Dismiss</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
}
