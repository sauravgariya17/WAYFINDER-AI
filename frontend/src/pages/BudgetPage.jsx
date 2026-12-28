import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { Plus, Trash2, Wallet } from "lucide-react";
import { api } from "../services/api";

const COLORS = ["#0f4c5c", "#e07a5f", "#1d7874", "#f59e0b", "#6366f1", "#64748b"];
const CATEGORIES = ["Transportation", "Accommodation", "Food", "Activities", "Shopping", "Miscellaneous"];

export default function BudgetPage() {
  const [params] = useSearchParams();
  const [trips, setTrips] = useState([]);
  const [tripId, setTripId] = useState(params.get("tripId") || "");
  const [summary, setSummary] = useState(null);
  const [expenses, setExpenses] = useState([]);
  const [rates, setRates] = useState(null);
  const [form, setForm] = useState({
    title: "",
    category: "Food",
    amount: "",
    expense_date: new Date().toISOString().slice(0, 10),
    notes: "",
    split_equally: false,
  });
  const [error, setError] = useState("");

  useEffect(() => {
    api.trips().then((list) => {
      setTrips(list);
      if (!tripId && list.length > 0) setTripId(String(list[0].id));
    }).catch(() => {});
    api.currencyRates("INR").then(setRates).catch(() => {});
  }, []);

  const loadBudget = async (id) => {
    if (!id) return;
    const [sum, exps] = await Promise.all([
      api.budgetSummary(id),
      api.expenses(id),
    ]);
    setSummary(sum);
    setExpenses(exps);
  };

  useEffect(() => {
    loadBudget(tripId);
  }, [tripId]);

  const handleAdd = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.addExpense(tripId, {
        ...form,
        amount: Number(form.amount),
      });
      setForm({ ...form, title: "", amount: "", notes: "" });
      loadBudget(tripId);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async (expId) => {
    await api.deleteExpense(tripId, expId);
    loadBudget(tripId);
  };

  const handleToggleSettle = async (expId, splitId) => {
    await api.toggleSettleSplit(tripId, expId, splitId);
    loadBudget(tripId);
  };

  const chartData = (summary?.by_category || [])
    .filter((c) => Number(c.actual) > 0)
    .map((c) => ({ name: c.category, value: Number(c.actual) }));

  return (
    <div className="flex-col gap-5">
      <div className="page-header">
        <div>
          <h1>Budget Dashboard</h1>
          <p>Exact Decimal expense tracking with category breakdowns and group split settlements.</p>
        </div>
        {trips.length > 0 && (
          <select className="select" style={{ width: 260 }} value={tripId} onChange={(e) => setTripId(e.target.value)}>
            {trips.map((t) => <option key={t.id} value={t.id}>{t.title}</option>)}
          </select>
        )}
      </div>

      {trips.length === 0 ? (
        <div className="card empty-state">
          <Wallet size={38} />
          <h3>No trips to track yet</h3>
          <p>Create a trip first to manage budgets and expenses.</p>
        </div>
      ) : (
        <>
          {summary && (
            <div className="stat-grid">
              <div className="stat-card"><div><div className="stat-label">Trip Budget</div><div className="stat-value">{summary.currency_code} {Number(summary.trip_budget).toLocaleString("en-IN")}</div></div></div>
              <div className="stat-card"><div><div className="stat-label">Estimated Itinerary</div><div className="stat-value">{summary.currency_code} {Number(summary.estimated_itinerary_cost).toLocaleString("en-IN")}</div></div></div>
              <div className="stat-card"><div><div className="stat-label">Actual Spent</div><div className="stat-value">{summary.currency_code} {Number(summary.total_actual_spent).toLocaleString("en-IN")}</div></div></div>
              <div className="stat-card">
                <div>
                  <div className="stat-label">Remaining</div>
                  <div className="stat-value" style={{ color: summary.is_over_budget ? "var(--danger)" : "var(--success)" }}>
                    {summary.currency_code} {Number(summary.remaining_budget).toLocaleString("en-IN")}
                  </div>
                </div>
              </div>
            </div>
          )}

          {summary && Number(summary.trip_budget) > 0 && (
            <div className="card">
              <div className="flex justify-between text-sm mb-2">
                <strong>Budget Usage</strong>
                <span>{summary.budget_used_percent}%</span>
              </div>
              <div style={{ height: 10, background: "var(--surface-alt)", borderRadius: 999, overflow: "hidden" }}>
                <div
                  style={{
                    height: "100%",
                    width: `${Math.min(100, summary.budget_used_percent)}%`,
                    background: summary.is_over_budget ? "var(--danger)" : "var(--primary)",
                    transition: "width 0.3s ease",
                  }}
                />
              </div>
            </div>
          )}

          <div className="grid-2">
            <div className="card">
              <h3 className="mb-3">Add Expense</h3>
              {error && <div className="alert alert-error mb-3">{error}</div>}
              <form onSubmit={handleAdd} className="flex-col gap-3">
                <input className="input" placeholder="Expense title (e.g., Train to Rishikesh)" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
                <div className="grid-2">
                  <select className="select" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                    {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
                  </select>
                  <input type="number" step="0.01" min="0.01" className="input" placeholder="Amount" value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} required />
                </div>
                <div className="grid-2">
                  <input type="date" className="input" value={form.expense_date} onChange={(e) => setForm({ ...form, expense_date: e.target.value })} required />
                  <label className="flex items-center gap-2 text-sm">
                    <input type="checkbox" checked={form.split_equally} onChange={(e) => setForm({ ...form, split_equally: e.target.checked })} />
                    Split equally across group
                  </label>
                </div>
                <button type="submit" className="btn btn-primary btn-sm" style={{ alignSelf: "flex-start" }}>
                  <Plus size={15} /> Log Expense
                </button>
              </form>
            </div>

            <div className="card">
              <h3 className="mb-3">Spending by Category</h3>
              {chartData.length === 0 ? (
                <p className="text-muted text-sm">Log an expense to visualize category distribution.</p>
              ) : (
                <div style={{ width: "100%", height: 240 }}>
                  <ResponsiveContainer>
                    <PieChart>
                      <Pie data={chartData} dataKey="value" nameKey="name" innerRadius={55} outerRadius={88} paddingAngle={3}>
                        {chartData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                      </Pie>
                      <Tooltip formatter={(val) => `₹${Number(val).toLocaleString("en-IN")}`} />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              )}
              {rates?.available && (
                <div className="text-xs text-muted mt-3" style={{ borderTop: "1px solid var(--border)", paddingTop: 10 }}>
                  Live FX from INR: {["USD", "EUR", "GBP"].filter((c) => rates.rates[c]).map((c) => `100 INR ≈ ${(rates.rates[c] * 100).toFixed(2)} ${c}`).join(" • ")}
                </div>
              )}
            </div>
          </div>

          <div className="card">
            <h3 className="mb-3">Expense History</h3>
            {expenses.length === 0 ? (
              <p className="text-muted text-sm">No expenses recorded for this trip yet.</p>
            ) : (
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr><th>Date</th><th>Title</th><th>Category</th><th>Paid By</th><th>Amount</th><th>Splits</th><th></th></tr>
                  </thead>
                  <tbody>
                    {expenses.map((e) => (
                      <tr key={e.id}>
                        <td>{e.expense_date}</td>
                        <td><strong>{e.title}</strong></td>
                        <td><span className="badge">{e.category}</span></td>
                        <td>{e.paid_by_name}</td>
                        <td><strong>{e.currency_code} {Number(e.amount).toLocaleString("en-IN")}</strong></td>
                        <td>
                          {e.splits?.length > 0 ? (
                            <div className="flex gap-1 flex-wrap">
                              {e.splits.map((s) => (
                                <button
                                  key={s.id}
                                  onClick={() => handleToggleSettle(e.id, s.id)}
                                  className={`badge ${s.is_settled ? "badge-success" : "badge-warning"}`}
                                  style={{ border: "none", cursor: "pointer" }}
                                  title="Click to toggle settled status"
                                >
                                  {s.user_name.split(" ")[0]}: {s.share_amount} {s.is_settled ? "✓" : ""}
                                </button>
                              ))}
                            </div>
                          ) : (
                            <span className="text-xs text-muted">Individual</span>
                          )}
                        </td>
                        <td>
                          <button onClick={() => handleDelete(e.id)} className="btn btn-ghost btn-sm"><Trash2 size={14} /></button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
