import { useEffect, useState } from "react";
import { getPreferences, updatePreferences } from "./api";

const emptyPreferences = { skills: "", graduation_year: "", preferred_roles: "", preferred_locations: "", minimum_stipend: "" };

export default function PreferencesPanel() {
  const [form, setForm] = useState(emptyPreferences);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    getPreferences().then((data) => setForm({ ...data, graduation_year: data.graduation_year || "", minimum_stipend: data.minimum_stipend || "" })).catch((err) => setError(err.message));
  }, []);

  function change(event) { setForm({ ...form, [event.target.name]: event.target.value }); }
  async function save(event) {
    event.preventDefault(); setError("");
    try {
      await updatePreferences({ ...form, graduation_year: form.graduation_year ? Number(form.graduation_year) : null, minimum_stipend: form.minimum_stipend ? Number(form.minimum_stipend) : null });
      setMessage("Preferences saved. Job search and AI Assistant will use them.");
    } catch (err) { setError(err.message); }
  }

  return <section className="feature-card"><div className="section-title"><div><p className="eyebrow">Settings</p><h2>Your job preferences</h2></div></div>
    <p className="feature-intro">Use commas for lists, for example: <em>Python, React, FastAPI</em>.</p>
    {error && <p className="alert error">{error}</p>}{message && <p className="alert success">{message}</p>}
    <form className="preferences-form" onSubmit={save}>
      <label>Skills</label><input name="skills" value={form.skills} onChange={change} placeholder="Python, React, FastAPI" />
      <label>Graduation year</label><input type="number" name="graduation_year" value={form.graduation_year} onChange={change} placeholder="2028" />
      <label>Preferred roles</label><input name="preferred_roles" value={form.preferred_roles} onChange={change} placeholder="Backend Engineer, Full Stack" />
      <label>Preferred locations</label><input name="preferred_locations" value={form.preferred_locations} onChange={change} placeholder="Bengaluru, Remote" />
      <label>Minimum monthly stipend (₹)</label><input type="number" name="minimum_stipend" value={form.minimum_stipend} onChange={change} placeholder="30000" />
      <button className="primary compact-button">Save preferences</button>
    </form>
  </section>;
}
