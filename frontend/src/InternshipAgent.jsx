import { useEffect, useState } from "react";
import { clearChatMessages, getChatMessages, sendChatMessage } from "./api";

export default function InternshipAgent() {
  const [messages, setMessages] = useState([]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => { getChatMessages().then(setMessages).catch((err) => setError(err.message)); }, []);
  async function send(event) {
    event.preventDefault(); if (!message.trim()) return;
    const userMessage = message.trim(); setMessage(""); setLoading(true); setError("");
    setMessages([...messages, { role: "user", content: userMessage }]);
    try {
      const data = await sendChatMessage(userMessage);
      setMessages((current) => [...current, { role: "assistant", content: data.reply }]);
    } catch (err) { setError(err.message); } finally { setLoading(false); }
  }
  async function clearHistory() {
    if (!window.confirm("Clear your AI Assistant chat history? Preferences will stay saved.")) return;
    try { await clearChatMessages(); setMessages([]); } catch (err) { setError(err.message); }
  }

  return <section className="feature-card"><div className="section-title"><div><p className="eyebrow">Tool-calling agent</p><h2>AI Internship Assistant</h2></div><button className="secondary" onClick={clearHistory}>Clear chat history</button></div>
    <p className="feature-intro">Try: “Find three backend internships matching my skills for 2028 graduates.” To save one, ask with its listing id.</p>
    <div className="chat-box">{messages.length === 0 && <p className="small-text">Your chat history is private and stored separately from preferences.</p>}{messages.map((item, index) => <p className={`chat-message ${item.role}`} key={item.id || index}><strong>{item.role === "user" ? "You" : "Assistant"}:</strong> {item.content}</p>)}</div>
    {error && <p className="alert error">{error}</p>}
    <form className="chat-form" onSubmit={send}><input value={message} onChange={(event) => setMessage(event.target.value)} placeholder="Ask about internships..." /><button className="primary" disabled={loading}>{loading ? "Thinking..." : "Send"}</button></form>
  </section>;
}
