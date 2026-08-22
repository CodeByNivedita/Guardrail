// Base URL of your FastAPI backend. Override with a .env file
// (VITE_API_BASE_URL=http://localhost:8000) if you deploy the backend elsewhere.
const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try {
      const body = await res.json();
      if (body.detail) detail = body.detail;
    } catch {
      // response wasn't JSON — keep the default status text
    }
    const err = new Error(detail);
    err.status = res.status;
    throw err;
  }

  return res.json();
}

export const api = {
  health: () => request("/api/health"),
  metrics: () => request("/api/metrics"),
  chat: (message) =>
    request("/api/chat", {
      method: "POST",
      body: JSON.stringify({ message }),
    }),
  recentAudit: (limit = 12) => request(`/api/audit/recent?limit=${limit}`),
};
