import { useEffect, useState } from "react";
import { BookOpen, Calendar, ImagePlus, MapPin, Trash2 } from "lucide-react";
import { api, fetchProtectedBlobUrl } from "../services/api";

function ProtectedMemoryPhoto({ path, alt }) {
  const [url, setUrl] = useState(null);
  useEffect(() => {
    let mounted = true;
    let objectUrl = null;
    fetchProtectedBlobUrl(path).then((u) => {
      if (mounted) {
        objectUrl = u;
        setUrl(u);
      }
    });
    return () => {
      mounted = false;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [path]);
  if (!url) return null;
  return <img src={url} alt={alt} style={{ width: "100%", height: 220, objectFit: "cover", borderRadius: 12 }} />;
}

export default function JournalPage() {
  const [memories, setMemories] = useState([]);
  const [trips, setTrips] = useState([]);
  const [title, setTitle] = useState("");
  const [story, setStory] = useState("");
  const [memoryDate, setMemoryDate] = useState(new Date().toISOString().slice(0, 10));
  const [locationName, setLocationName] = useState("");
  const [mood, setMood] = useState("Inspired");
  const [tripId, setTripId] = useState("");
  const [photo, setPhoto] = useState(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const load = () => {
    api.memories().then(setMemories).catch(() => {});
  };

  useEffect(() => {
    load();
    api.trips().then(setTrips).catch(() => {});
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const fd = new FormData();
      fd.append("title", title);
      fd.append("story", story);
      fd.append("memory_date", memoryDate);
      if (locationName) fd.append("location_name", locationName);
      if (mood) fd.append("mood", mood);
      if (tripId) fd.append("trip_id", tripId);
      if (photo) fd.append("photo", photo);
      await api.createMemory(fd);
      setTitle(""); setStory(""); setLocationName(""); setPhoto(null);
      load();
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id) => {
    await api.deleteMemory(id);
    load();
  };

  return (
    <div className="flex-col gap-5">
      <div className="page-header">
        <div>
          <h1>Travel Journal</h1>
          <p>Capture private memories and validated photos stored securely outside public directories.</p>
        </div>
      </div>

      <div className="grid-2" style={{ gridTemplateColumns: "380px 1fr", alignItems: "start" }}>
        <form onSubmit={handleSubmit} className="card flex-col gap-3">
          <h3>Add Travel Memory</h3>
          {error && <div className="alert alert-error">{error}</div>}
          <input className="input" placeholder="Memory title *" value={title} onChange={(e) => setTitle(e.target.value)} required />
          <div className="grid-2">
            <input type="date" className="input" value={memoryDate} onChange={(e) => setMemoryDate(e.target.value)} required />
            <input className="input" placeholder="Location" value={locationName} onChange={(e) => setLocationName(e.target.value)} />
          </div>
          <div className="grid-2">
            <select className="select" value={mood} onChange={(e) => setMood(e.target.value)}>
              <option>Inspired</option>
              <option>Adventurous</option>
              <option>Peaceful</option>
              <option>Grateful</option>
              <option>Excited</option>
            </select>
            <select className="select" value={tripId} onChange={(e) => setTripId(e.target.value)}>
              <option value="">Link trip (optional)</option>
              {trips.map((t) => <option key={t.id} value={t.id}>{t.title}</option>)}
            </select>
          </div>
          <textarea className="textarea" placeholder="Write the story behind this moment..." value={story} onChange={(e) => setStory(e.target.value)} required />
          <label className="btn btn-outline btn-sm" style={{ alignSelf: "flex-start" }}>
            <ImagePlus size={15} /> {photo ? photo.name : "Upload Photo (JPEG/PNG/WebP, max 5MB)"}
            <input type="file" accept="image/jpeg,image/png,image/webp" hidden onChange={(e) => setPhoto(e.target.files?.[0] || null)} />
          </label>
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? "Saving..." : "Save Memory"}
          </button>
        </form>

        <div className="flex-col gap-4">
          {memories.length === 0 ? (
            <div className="card empty-state"><BookOpen size={38} /><h3>Your journal is empty</h3><p>Record your first travel moment on the left.</p></div>
          ) : (
            memories.map((m) => (
              <div key={m.id} className="card flex-col gap-3">
                <div className="flex items-center justify-between gap-2">
                  <div>
                    <div className="flex gap-2 mb-1">
                      {m.mood && <span className="badge badge-accent">{m.mood}</span>}
                      {m.trip_title && <span className="badge badge-primary">{m.trip_title}</span>}
                    </div>
                    <h3>{m.title}</h3>
                    <div className="text-xs text-muted flex gap-3 mt-1">
                      <span className="flex items-center gap-1"><Calendar size={12} /> {m.memory_date}</span>
                      {m.location_name && <span className="flex items-center gap-1"><MapPin size={12} /> {m.location_name}</span>}
                    </div>
                  </div>
                  <button onClick={() => handleDelete(m.id)} className="btn btn-ghost btn-sm"><Trash2 size={14} /></button>
                </div>
                {m.has_image && m.image_url && <ProtectedMemoryPhoto path={m.image_url} alt={m.title} />}
                <p className="text-sm text-muted" style={{ whiteSpace: "pre-wrap" }}>{m.story}</p>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
