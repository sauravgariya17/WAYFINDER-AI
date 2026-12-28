import { useEffect, useState } from "react";
import { Search, SlidersHorizontal, Sparkles } from "lucide-react";
import { DestinationCard } from "../components/DestinationCard";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

export default function ExplorePage() {
  const { isAuthenticated } = useAuth();
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [states, setStates] = useState([]);
  const [categories, setCategories] = useState([]);
  const [savedIds, setSavedIds] = useState(new Set());

  const [q, setQ] = useState("");
  const [stateId, setStateId] = useState("");
  const [category, setCategory] = useState("");
  const [hiddenOnly, setHiddenOnly] = useState(false);
  const [sortBy, setSortBy] = useState("name");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.states().then(setStates).catch(() => {});
    api.categories().then(setCategories).catch(() => {});
    if (isAuthenticated) {
      api.savedDestinations()
        .then((rows) => setSavedIds(new Set(rows.map((r) => r.destination_id))))
        .catch(() => {});
    }
  }, [isAuthenticated]);

  const fetchDestinations = async (targetPage = page) => {
    setLoading(true);
    try {
      const data = await api.destinations({
        q: q.trim() || undefined,
        state_id: stateId || undefined,
        category: category || undefined,
        hidden_gem: hiddenOnly ? true : undefined,
        sort_by: sortBy,
        page: targetPage,
        page_size: 12,
      });
      setItems(data.items);
      setTotal(data.total);
      setPage(data.page);
      setTotalPages(data.total_pages);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDestinations(1);
  }, [stateId, category, hiddenOnly, sortBy]);

  const handleSearch = (e) => {
    e.preventDefault();
    fetchDestinations(1);
  };

  const handleToggleSave = async (dest) => {
    if (!isAuthenticated) {
      alert("Please log in to save destinations.");
      return;
    }
    const next = new Set(savedIds);
    if (next.has(dest.id)) {
      await api.unsaveDestination(dest.id);
      next.delete(dest.id);
    } else {
      await api.saveDestination(dest.id);
      next.add(dest.id);
    }
    setSavedIds(next);
  };

  return (
    <div className="flex-col gap-5">
      <div className="page-header">
        <div>
          <h1>Explore Destinations</h1>
          <p>Browse {total} curated Indian destinations across mountains, heritage cities, beaches, and hidden gems.</p>
        </div>
        <button
          type="button"
          className={`btn btn-sm ${hiddenOnly ? "btn-accent" : "btn-outline"}`}
          onClick={() => setHiddenOnly((v) => !v)}
        >
          <Sparkles size={14} /> {hiddenOnly ? "Showing Hidden Gems" : "Hidden Gems Only"}
        </button>
      </div>

      <div className="card">
        <form onSubmit={handleSearch} className="flex gap-3 flex-wrap items-center">
          <div style={{ flex: "2 1 240px", position: "relative" }}>
            <Search size={16} style={{ position: "absolute", left: 12, top: 13, color: "var(--ink-soft)" }} />
            <input
              className="input"
              style={{ paddingLeft: 36 }}
              placeholder="Search destinations, cities, or states..."
              value={q}
              onChange={(e) => setQ(e.target.value)}
            />
          </div>
          <select className="select" style={{ flex: "1 1 160px" }} value={stateId} onChange={(e) => setStateId(e.target.value)}>
            <option value="">All States</option>
            {states.map((s) => (
              <option key={s.id} value={s.id}>{s.name}</option>
            ))}
          </select>
          <select className="select" style={{ flex: "1 1 150px" }} value={category} onChange={(e) => setCategory(e.target.value)}>
            <option value="">All Categories</option>
            {categories.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
          <select className="select" style={{ flex: "0 1 150px" }} value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
            <option value="name">Sort: Name</option>
            <option value="category">Sort: Category</option>
            <option value="entry_fee">Sort: Entry Fee</option>
          </select>
          <button type="submit" className="btn btn-primary">
            <SlidersHorizontal size={15} /> Filter
          </button>
        </form>
      </div>

      {loading ? (
        <div className="center-loader">
          <div className="spinner" />
          <span>Finding destinations...</span>
        </div>
      ) : items.length === 0 ? (
        <div className="card empty-state">
          <h3>No destinations matched</h3>
          <p>Try clearing filters or searching for another city or state.</p>
          <button
            className="btn btn-outline btn-sm"
            onClick={() => { setQ(""); setStateId(""); setCategory(""); setHiddenOnly(false); }}
          >
            Reset Filters
          </button>
        </div>
      ) : (
        <>
          <div className="grid-4">
            {items.map((d) => (
              <DestinationCard
                key={d.id}
                destination={d}
                isSaved={savedIds.has(d.id)}
                onToggleSave={isAuthenticated ? handleToggleSave : undefined}
              />
            ))}
          </div>
          {totalPages > 1 && (
            <div className="flex items-center justify-between mt-3">
              <button
                className="btn btn-outline btn-sm"
                disabled={page <= 1}
                onClick={() => fetchDestinations(page - 1)}
              >
                Previous
              </button>
              <span className="text-sm text-muted">
                Page {page} of {totalPages}
              </span>
              <button
                className="btn btn-outline btn-sm"
                disabled={page >= totalPages}
                onClick={() => fetchDestinations(page + 1)}
              >
                Next
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
