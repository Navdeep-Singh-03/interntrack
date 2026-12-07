// Vercel supplies VITE_API_BASE_URL during deployment.
// The local value keeps development working without extra setup.
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const token = localStorage.getItem("interntrack_token");
  const headers = { "Content-Type": "application/json", ...options.headers };
  if (token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new Error(data?.detail || "Request failed. Please try again.");
  return data;
}

export const register = (details) => request("/auth/register", { method: "POST", body: JSON.stringify(details) });
export const login = (details) => request("/auth/login", { method: "POST", body: JSON.stringify(details) });
export const getApplications = (search, status) => {
  const params = new URLSearchParams();
  if (search) params.set("search", search);
  if (status) params.set("status_filter", status);
  return request(`/applications?${params.toString()}`);
};
export const createApplication = (application) => request("/applications", { method: "POST", body: JSON.stringify(application) });
export const updateApplication = (id, application) => request(`/applications/${id}`, { method: "PUT", body: JSON.stringify(application) });
export const deleteApplication = (id) => request(`/applications/${id}`, { method: "DELETE" });
export const getProfileNotes = () => request("/profile-notes");
export const createProfileNote = (note) => request("/profile-notes", { method: "POST", body: JSON.stringify(note) });
export const deleteProfileNote = (id) => request(`/profile-notes/${id}`, { method: "DELETE" });
export const getJobFit = (jobDescription) => request("/job-fit", { method: "POST", body: JSON.stringify({ job_description: jobDescription }) });
export const getPreferences = () => request("/preferences");
export const updatePreferences = (preferences) => request("/preferences", { method: "PUT", body: JSON.stringify(preferences) });
export const searchJobs = (search) => request("/job-search", { method: "POST", body: JSON.stringify(search) });
export const saveDiscoveredJob = (id) => request(`/listings/${id}/save`, { method: "POST" });
export const getChatMessages = () => request("/chat/messages");
export const sendChatMessage = (message) => request("/chat", { method: "POST", body: JSON.stringify({ message }) });
export const clearChatMessages = () => request("/chat/messages", { method: "DELETE" });
