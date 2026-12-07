import { useState } from "react";
import { saveDiscoveredJob, searchJobs } from "./api";

export default function DiscoverInternships() {
  const [query, setQuery] = useState("");
  const [location, setLocation] = useState("");
  const [graduationYear, setGraduationYear] = useState("");
  const [minimumStipend, setMinimumStipend] = useState("");
  const [jobs, setJobs] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  async function search(event) {
    event.preventDefault(); setLoading(true); setError("");
    try {
      setJobs(await searchJobs({ query, location: location || null, graduation_year: graduationYear ? Number(graduationYear) : null, minimum_stipend: minimumStipend ? Number(minimumStipend) : null }));
    } catch (err) { setError(err.message); } finally { setLoading(false); }
  }

  async function saveJob(id) {
    setError("");
    try { const data = await saveDiscoveredJob(id); setMessage(data.message); }
    catch (err) { setError(err.message); }
  }

  return <section className="feature-card"><div className="section-title"><div><p className="eyebrow">Demo job index</p><h2>Discover internships</h2></div></div>
    <p className="feature-intro">Search naturally. Optional filters are applied only when you fill them in.</p>
    <form className="discover-form" onSubmit={search}>
      <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="e.g. Python backend development" minLength="2" required />
      <input value={location} onChange={(event) => setLocation(event.target.value)} placeholder="Location (optional)" />
      <input type="number" value={graduationYear} onChange={(event) => setGraduationYear(event.target.value)} placeholder="Graduation year" />
      <input type="number" value={minimumStipend} onChange={(event) => setMinimumStipend(event.target.value)} placeholder="Min stipend ₹" />
      <button className="primary compact-button" disabled={loading}>{loading ? "Searching..." : "Search jobs"}</button>
    </form>
    {error && <p className="alert error">{error}</p>}
    {message && <p className="alert success">{message}</p>}
    <div className="job-results">{jobs.map((job) => <article className="job-card" key={job.id}>
      <div><p className="match-score">{job.match_score}% match</p><h3>{job.role}</h3><strong>{job.company}</strong></div>
      <p>{job.location} · ₹{job.stipend}/month · {job.graduation_year || "Any graduation year"}</p>
      <p className="small-text">Matching skills: {job.matching_skills.length ? job.matching_skills.join(", ") : "No saved skill match yet"}</p>
      <p className="small-text">{job.explanation}</p>
      <button className="secondary save-job-button" onClick={() => saveJob(job.id)}>Save to tracker</button>
    </article>)}</div>
  </section>;
}
