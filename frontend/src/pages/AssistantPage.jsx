import { useEffect, useRef, useState } from "react";
import { Bot, MessageSquarePlus, Send } from "lucide-react";
import { api } from "../services/api";

const PROMPTS = [
  "What should I visit in Rishikesh?",
  "How can I reduce my travel budget?",
  "What is the best season to visit Rajasthan?",
  "Give me a smart packing checklist.",
];

export default function AssistantPage() {
  const [sessions, setSessions] = useState([]);
  const [trips, setTrips] = useState([]);
  const [sessionId, setSessionId] = useState("");
  const [tripId, setTripId] = useState("");
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const endRef = useRef(null);

  useEffect(() => {
    api.chatSessions().then(setSessions).catch(() => {});
    api.trips().then(setTrips).catch(() => {});
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const openSession = async (sid) => {
    setSessionId(sid);
    const hist = await api.chatHistory(sid);
    setMessages(hist);
  };

  const startNew = () => {
    setSessionId("");
    setMessages([]);
  };

  const sendMessage = async (textToSend) => {
    const text = (textToSend ?? input).trim();
    if (!text) return;
    setInput("");
    setSending(true);
    try {
      const res = await api.chat({
        message: text,
        session_id: sessionId || undefined,
        trip_id: tripId ? Number(tripId) : undefined,
      });
      setSessionId(res.session_id);
      setMessages((prev) => [...prev, res.user_message, res.assistant_message]);
      api.chatSessions().then(setSessions).catch(() => {});
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="flex-col gap-4">
      <div className="page-header" style={{ marginBottom: 4 }}>
        <div>
          <h1>AI Travel Assistant</h1>
          <p>Ask travel questions with persistent conversation history and optional trip context.</p>
        </div>
        <select className="select" style={{ width: 240 }} value={tripId} onChange={(e) => setTripId(e.target.value)}>
          <option value="">No active trip context</option>
          {trips.map((t) => <option key={t.id} value={t.id}>Context: {t.title}</option>)}
        </select>
      </div>

      <div className="chat-shell">
        <div className="card flex-col gap-3" style={{ overflowY: "auto" }}>
          <button onClick={startNew} className="btn btn-primary btn-sm">
            <MessageSquarePlus size={15} /> New Conversation
          </button>
          <div className="flex-col gap-2">
            {sessions.map((s) => (
              <button
                key={s.session_id}
                onClick={() => openSession(s.session_id)}
                className={`btn btn-sm ${sessionId === s.session_id ? "btn-outline" : "btn-ghost"}`}
                style={{ justifyContent: "flex-start", textAlign: "left", overflow: "hidden", textOverflow: "ellipsis" }}
              >
                {s.title}
              </button>
            ))}
          </div>
        </div>

        <div className="card flex-col" style={{ padding: 0, overflow: "hidden" }}>
          <div style={{ flex: 1, overflowY: "auto", padding: 20, display: "flex", flexDirection: "column", gap: 12 }}>
            {messages.length === 0 ? (
              <div className="empty-state" style={{ margin: "auto" }}>
                <Bot size={40} color="var(--primary)" />
                <h3>How can I help plan your trip?</h3>
                <div className="flex gap-2 flex-wrap" style={{ justifyContent: "center" }}>
                  {PROMPTS.map((p) => (
                    <button key={p} className="btn btn-outline btn-sm" onClick={() => sendMessage(p)}>
                      {p}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((m) => (
                <div key={m.id} className={`chat-bubble ${m.role === "user" ? "chat-user" : "chat-assistant"}`}>
                  {m.content}
                </div>
              ))
            )}
            <div ref={endRef} />
          </div>

          <form
            onSubmit={(e) => { e.preventDefault(); sendMessage(); }}
            style={{ borderTop: "1px solid var(--border)", padding: 14, display: "flex", gap: 10 }}
          >
            <input
              className="input"
              placeholder="Ask about destinations, weather, packing, or budgets..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              disabled={sending}
            />
            <button type="submit" className="btn btn-primary" disabled={sending || !input.trim()}>
              <Send size={16} /> {sending ? "..." : "Send"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
