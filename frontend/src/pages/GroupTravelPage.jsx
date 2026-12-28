import { useEffect, useState } from "react";
import { Check, MessageSquare, ThumbsDown, ThumbsUp, Trash2, UserPlus, Users, X } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

export default function GroupTravelPage() {
  const { user } = useAuth();
  const [trips, setTrips] = useState([]);
  const [tripId, setTripId] = useState("");
  const [invitations, setInvitations] = useState([]);
  const [collaborators, setCollaborators] = useState([]);
  const [comments, setComments] = useState([]);
  const [votes, setVotes] = useState([]);
  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteRole, setInviteRole] = useState("editor");
  const [commentText, setCommentText] = useState("");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const loadBase = async () => {
    const [t, inv] = await Promise.all([
      api.trips().catch(() => []),
      api.myInvitations().catch(() => []),
    ]);
    setTrips(t);
    setInvitations(inv);
    if (!tripId && t.length > 0) setTripId(String(t[0].id));
  };

  const loadTripData = async (id) => {
    if (!id) return;
    const [c, cm, v] = await Promise.all([
      api.collaborators(id).catch(() => []),
      api.tripComments(id).catch(() => []),
      api.tripVotes(id).catch(() => []),
    ]);
    setCollaborators(c);
    setComments(cm);
    setVotes(v);
  };

  useEffect(() => {
    loadBase();
  }, []);

  useEffect(() => {
    loadTripData(tripId);
  }, [tripId]);

  const currentTrip = trips.find((t) => String(t.id) === String(tripId));

  const respondInvite = async (invId, action) => {
    await api.respondInvitation(invId, action);
    loadBase();
    loadTripData(tripId);
  };

  const sendInvite = async (e) => {
    e.preventDefault();
    setMsg(""); setErr("");
    try {
      await api.inviteCollaborator(tripId, { invitee_email: inviteEmail, role: inviteRole });
      setInviteEmail("");
      setMsg("Invitation sent!");
    } catch (e2) {
      setErr(e2.message);
    }
  };

  const postComment = async (e) => {
    e.preventDefault();
    if (!commentText.trim()) return;
    await api.addComment(tripId, commentText.trim());
    setCommentText("");
    loadTripData(tripId);
  };

  const handleVote = async (destId, vote) => {
    await api.castVote(tripId, destId, vote);
    loadTripData(tripId);
  };

  const removeMember = async (uid) => {
    await api.removeCollaborator(tripId, uid);
    loadTripData(tripId);
  };

  return (
    <div className="flex-col gap-5">
      <div className="page-header">
        <div>
          <h1>Group Travel Collaboration</h1>
          <p>Invite friends with owner, editor, or viewer roles, vote on destinations, and coordinate plans.</p>
        </div>
        {trips.length > 0 && (
          <select className="select" style={{ width: 250 }} value={tripId} onChange={(e) => setTripId(e.target.value)}>
            {trips.map((t) => <option key={t.id} value={t.id}>{t.title}</option>)}
          </select>
        )}
      </div>

      {invitations.filter((i) => i.status === "pending").length > 0 && (
        <div className="card">
          <h3 className="mb-3">Pending Invitations</h3>
          <div className="flex-col gap-2">
            {invitations.filter((i) => i.status === "pending").map((inv) => (
              <div key={inv.id} className="flex items-center justify-between flex-wrap gap-2" style={{ padding: 12, background: "var(--primary-soft)", borderRadius: 10 }}>
                <div>
                  <strong>{inv.trip_title}</strong>
                  <div className="text-xs text-muted">Invited by {inv.inviter_name} as <strong>{inv.role}</strong></div>
                </div>
                <div className="flex gap-2">
                  <button className="btn btn-primary btn-sm" onClick={() => respondInvite(inv.id, "accept")}><Check size={14} /> Accept</button>
                  <button className="btn btn-outline btn-sm" onClick={() => respondInvite(inv.id, "reject")}><X size={14} /> Decline</button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {msg && <div className="alert alert-success">{msg}</div>}
      {err && <div className="alert alert-error">{err}</div>}

      {!currentTrip ? (
        <div className="card empty-state"><Users size={38} /><h3>No trips yet</h3><p>Create a trip to invite collaborators.</p></div>
      ) : (
        <div className="grid-2">
          <div className="flex-col gap-4">
            <div className="card">
              <h3 className="mb-3">Members ({collaborators.length})</h3>
              <div className="flex-col gap-2 mb-4">
                {collaborators.map((c) => (
                  <div key={`${c.user_id}-${c.role}`} className="flex items-center justify-between" style={{ padding: 10, background: "var(--bg)", borderRadius: 10 }}>
                    <div>
                      <div className="font-semibold text-sm">{c.user_name}</div>
                      <div className="text-xs text-muted">{c.user_email}</div>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="badge badge-primary">{c.role}</span>
                      {currentTrip.my_role === "owner" && c.role !== "owner" && (
                        <button className="btn btn-ghost btn-sm" onClick={() => removeMember(c.user_id)}><Trash2 size={14} /></button>
                      )}
                    </div>
                  </div>
                ))}
              </div>

              {currentTrip.my_role === "owner" && (
                <form onSubmit={sendInvite} className="flex-col gap-2" style={{ borderTop: "1px solid var(--border)", paddingTop: 14 }}>
                  <h4 style={{ fontSize: "0.92rem" }}>Invite Collaborator</h4>
                  <input type="email" className="input" placeholder="friend@example.com" value={inviteEmail} onChange={(e) => setInviteEmail(e.target.value)} required />
                  <div className="flex gap-2">
                    <select className="select" value={inviteRole} onChange={(e) => setInviteRole(e.target.value)}>
                      <option value="editor">Editor (can modify itinerary & expenses)</option>
                      <option value="viewer">Viewer (read, comment & vote)</option>
                    </select>
                    <button type="submit" className="btn btn-primary btn-sm"><UserPlus size={14} /> Invite</button>
                  </div>
                </form>
              )}
            </div>

            {currentTrip.destinations?.length > 0 && (
              <div className="card">
                <h3 className="mb-3">Destination Voting</h3>
                <div className="flex-col gap-2">
                  {currentTrip.destinations.filter((d) => d.destination_id).map((d) => {
                    const summary = votes.find((v) => v.destination_id === d.destination_id);
                    return (
                      <div key={d.id} className="flex items-center justify-between" style={{ padding: 10, background: "var(--bg)", borderRadius: 10 }}>
                        <span className="font-semibold text-sm">{d.name}</span>
                        <div className="flex gap-2">
                          <button className={`btn btn-sm ${summary?.my_vote === "up" ? "btn-primary" : "btn-outline"}`} onClick={() => handleVote(d.destination_id, "up")}>
                            <ThumbsUp size={13} /> {summary?.upvotes || 0}
                          </button>
                          <button className={`btn btn-sm ${summary?.my_vote === "down" ? "btn-danger" : "btn-outline"}`} onClick={() => handleVote(d.destination_id, "down")}>
                            <ThumbsDown size={13} /> {summary?.downvotes || 0}
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </div>

          <div className="card flex-col gap-3">
            <h3 className="flex items-center gap-2"><MessageSquare size={18} /> Group Discussion</h3>
            <div className="flex-col gap-2" style={{ maxHeight: 360, overflowY: "auto" }}>
              {comments.length === 0 ? (
                <p className="text-muted text-sm">No comments yet. Start planning with your group!</p>
              ) : (
                comments.map((cm) => (
                  <div key={cm.id} style={{ padding: 10, borderRadius: 10, background: cm.user_id === user?.id ? "var(--primary-soft)" : "var(--bg)" }}>
                    <div className="text-xs font-semibold">{cm.user_name}</div>
                    <p className="text-sm mt-1">{cm.content}</p>
                  </div>
                ))
              )}
            </div>
            <form onSubmit={postComment} className="flex gap-2 mt-2">
              <input className="input" placeholder="Write a message..." value={commentText} onChange={(e) => setCommentText(e.target.value)} />
              <button type="submit" className="btn btn-primary btn-sm">Send</button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
