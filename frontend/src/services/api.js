const API_ROOT = import.meta.env.VITE_API_URL || "";

const TOKEN_KEY = "cybersentinel_token";
let onUnauthorized = () => {};
export const getToken = () => sessionStorage.getItem(TOKEN_KEY);
export const setToken = (token) =>
  token ? sessionStorage.setItem(TOKEN_KEY, token) : sessionStorage.removeItem(TOKEN_KEY);
export const setUnauthorizedHandler = (handler) => { onUnauthorized = handler; };

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_ROOT}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...(getToken() ? { Authorization: `Bearer ${getToken()}` } : {}),
        ...options.headers,
      },
    });
  } catch {
    throw new Error("Cannot reach the CyberSentinel API. Confirm the backend is running on port 8000.");
  }

  const body = await response.json().catch(() => ({}));
  if (response.status === 401 && !path.startsWith("/api/auth/login")) onUnauthorized();
  if (!response.ok) {
    throw new Error(body.detail || `The API returned HTTP ${response.status}.`);
  }
  return body;
}

export const api = {
  health: () => request("/api/health"),
  login: (email, password) =>
    request("/api/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }),
  register: (name, email, password) =>
    request("/api/auth/register", { method: "POST", body: JSON.stringify({ name, email, password }) }),
  me: () => request("/api/auth/me"),
  analytics: () => request("/api/analytics"),
  events: (params = {}) => request(`/api/events?${new URLSearchParams(params)}`),
  event: (id) => request(`/api/events/${encodeURIComponent(id)}`),
  investigate: (id, memoryEnabled) =>
    request(`/api/events/${encodeURIComponent(id)}/investigate`, {
      method: "POST",
      body: JSON.stringify({ memory_enabled: memoryEnabled }),
    }),
  compare: (id) =>
    request(`/api/investigations/compare/${encodeURIComponent(id)}`, { method: "POST" }),
  investigations: () => request("/api/investigations"),
  investigation: (id) => request(`/api/investigations/${encodeURIComponent(id)}`),
  feedback: (id, data) =>
    request(`/api/investigations/${encodeURIComponent(id)}/feedback`, {
      method: "POST",
      body: JSON.stringify(data),
    }),
  memories: () => request("/api/memories"),
};