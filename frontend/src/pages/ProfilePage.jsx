import { useEffect, useState } from "react";
import { CheckCircle2, KeyRound, Save, User } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

export default function ProfilePage() {
  const { user, refreshUser, logout } = useAuth();
  const [profile, setProfile] = useState({ name: "", phone: "", bio: "" });
  const [prefs, setPrefs] = useState({
    preferred_currency: "INR",
    travel_style: "balanced",
    interests: "",
    dietary_preferences: "",
    accommodation_preference: "",
    transportation_preference: "",
    home_city: "",
  });
  const [pw, setPw] = useState({ current_password: "", new_password: "" });
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  useEffect(() => {
    if (user) {
      setProfile({ name: user.name || "", phone: user.phone || "", bio: user.bio || "" });
    }
    api.getPreferences().then((p) => setPrefs({
      preferred_currency: p.preferred_currency || "INR",
      travel_style: p.travel_style || "balanced",
      interests: p.interests || "",
      dietary_preferences: p.dietary_preferences || "",
      accommodation_preference: p.accommodation_preference || "",
      transportation_preference: p.transportation_preference || "",
      home_city: p.home_city || "",
    })).catch(() => {});
  }, [user]);

  const saveProfile = async (e) => {
    e.preventDefault();
    setMsg(""); setErr("");
    try {
      await api.updateProfile(profile);
      await refreshUser();
      setMsg("Profile updated successfully.");
    } catch (e2) { setErr(e2.message); }
  };

  const savePrefs = async (e) => {
    e.preventDefault();
    setMsg(""); setErr("");
    try {
      await api.updatePreferences(prefs);
      setMsg("Travel preferences saved.");
    } catch (e2) { setErr(e2.message); }
  };

  const updatePassword = async (e) => {
    e.preventDefault();
    setMsg(""); setErr("");
    try {
      await api.changePassword(pw);
      setMsg("Password changed. Please sign in again.");
      setPw({ current_password: "", new_password: "" });
      setTimeout(() => logout(), 1200);
    } catch (e2) { setErr(e2.message); }
  };

  return (
    <div className="flex-col gap-5" style={{ maxWidth: 920 }}>
      <div className="page-header">
        <div>
          <h1>Profile & Settings</h1>
          <p>Manage your account details, travel preferences, and security credentials.</p>
        </div>
        <span className="badge badge-primary">Role: {user?.role}</span>
      </div>

      {msg && <div className="alert alert-success"><CheckCircle2 size={16} />{msg}</div>}
      {err && <div className="alert alert-error">{err}</div>}

      <div className="grid-2">
        <form onSubmit={saveProfile} className="card flex-col gap-3">
          <h3 className="flex items-center gap-2"><User size={18} /> Profile Information</h3>
          <div className="field"><label>Name</label><input className="input" value={profile.name} onChange={(e) => setProfile({ ...profile, name: e.target.value })} required /></div>
          <div className="field"><label>Email</label><input className="input" value={user?.email || ""} disabled /></div>
          <div className="field"><label>Phone</label><input className="input" value={profile.phone} onChange={(e) => setProfile({ ...profile, phone: e.target.value })} /></div>
          <div className="field"><label>Bio</label><textarea className="textarea" value={profile.bio} onChange={(e) => setProfile({ ...profile, bio: e.target.value })} /></div>
          <button type="submit" className="btn btn-primary btn-sm" style={{ alignSelf: "flex-start" }}><Save size={14} /> Save Profile</button>
        </form>

        <form onSubmit={savePrefs} className="card flex-col gap-3">
          <h3>Travel Preferences</h3>
          <div className="grid-2">
            <div className="field"><label>Currency</label><input className="input" maxLength={3} value={prefs.preferred_currency} onChange={(e) => setPrefs({ ...prefs, preferred_currency: e.target.value })} /></div>
            <div className="field"><label>Home City</label><input className="input" value={prefs.home_city} onChange={(e) => setPrefs({ ...prefs, home_city: e.target.value })} /></div>
          </div>
          <div className="field"><label>Travel Style</label><input className="input" value={prefs.travel_style} onChange={(e) => setPrefs({ ...prefs, travel_style: e.target.value })} /></div>
          <div className="field"><label>Interests</label><input className="input" value={prefs.interests} onChange={(e) => setPrefs({ ...prefs, interests: e.target.value })} /></div>
          <div className="field"><label>Dietary Preferences</label><input className="input" value={prefs.dietary_preferences} onChange={(e) => setPrefs({ ...prefs, dietary_preferences: e.target.value })} /></div>
          <button type="submit" className="btn btn-primary btn-sm" style={{ alignSelf: "flex-start" }}><Save size={14} /> Save Preferences</button>
        </form>
      </div>

      <form onSubmit={updatePassword} className="card flex-col gap-3" style={{ maxWidth: 460 }}>
        <h3 className="flex items-center gap-2"><KeyRound size={18} /> Change Password</h3>
        <div className="field"><label>Current Password</label><input type="password" className="input" value={pw.current_password} onChange={(e) => setPw({ ...pw, current_password: e.target.value })} required /></div>
        <div className="field"><label>New Password</label><input type="password" className="input" value={pw.new_password} onChange={(e) => setPw({ ...pw, new_password: e.target.value })} required minLength={8} /></div>
        <button type="submit" className="btn btn-outline btn-sm" style={{ alignSelf: "flex-start" }}>Update Password</button>
      </form>
    </div>
  );
}
