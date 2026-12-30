export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  (import.meta.env.PROD ? "https://wayfinder-ai-yuod.onrender.com" : "http://127.0.0.1:8000");

const ACCESS_KEY = "wf_access_token";
const REFRESH_KEY = "wf_refresh_token";

export const tokenStore = {
  getAccess: () => localStorage.getItem(ACCESS_KEY),
  getRefresh: () => localStorage.getItem(REFRESH_KEY),
  set: (access, refresh) => {
    if (access) localStorage.setItem(ACCESS_KEY, access);
    if (refresh) localStorage.setItem(REFRESH_KEY, refresh);
  },
  clear: () => {
    localStorage.removeItem(ACCESS_KEY);
    localStorage.removeItem(REFRESH_KEY);
  },
};

let refreshPromise = null;

async function refreshAccessToken() {
  const refreshToken = tokenStore.getRefresh();
  if (!refreshToken) return false;
  if (!refreshPromise) {
    refreshPromise = fetch(`${API_BASE_URL}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refreshToken }),
    })
      .then(async (res) => {
        if (!res.ok) {
          tokenStore.clear();
          return false;
        }
        const data = await res.json();
        tokenStore.set(data.access_token, data.refresh_token);
        return true;
      })
      .catch(() => {
        tokenStore.clear();
        return false;
      })
      .finally(() => {
        refreshPromise = null;
      });
  }
  return refreshPromise;
}

function extractError(data, fallback) {
  if (!data) return fallback;
  if (typeof data.detail === "string") return data.detail;
  if (Array.isArray(data.detail)) {
    return data.detail.map((d) => d.msg || JSON.stringify(d)).join("; ");
  }
  return fallback;
}

export async function apiRequest(path, options = {}, retry = true) {
  const { body, headers = {}, isForm = false, ...rest } = options;
  const finalHeaders = { ...headers };
  const token = tokenStore.getAccess();
  if (token) finalHeaders.Authorization = `Bearer ${token}`;
  if (body && !isForm && !finalHeaders["Content-Type"]) {
    finalHeaders["Content-Type"] = "application/json";
  }

  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...rest,
    headers: finalHeaders,
    body: body ? (isForm ? body : JSON.stringify(body)) : undefined,
  });

  if (res.status === 401 && retry && !path.startsWith("/auth/login") && !path.startsWith("/auth/refresh")) {
    const ok = await refreshAccessToken();
    if (ok) return apiRequest(path, options, false);
  }

  if (res.status === 204) return null;

  let data = null;
  const ct = res.headers.get("content-type") || "";
  if (ct.includes("application/json")) {
    data = await res.json().catch(() => null);
  }

  if (!res.ok) {
    const err = new Error(extractError(data, `Request failed (${res.status})`));
    err.status = res.status;
    err.data = data;
    throw err;
  }
  return data;
}

export async function fetchProtectedBlobUrl(path) {
  const token = tokenStore.getAccess();
  const res = await fetch(`${API_BASE_URL}${path}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (!res.ok) return null;
  const blob = await res.blob();
  return URL.createObjectURL(blob);
}

export const checkBackendHealth = () => apiRequest("/health");

export const api = {
  // Auth
  register: (payload) => apiRequest("/auth/register", { method: "POST", body: payload }),
  login: (payload) => apiRequest("/auth/login", { method: "POST", body: payload }),
  logout: (refreshToken) =>
    apiRequest("/auth/logout", { method: "POST", body: { refresh_token: refreshToken } }),
  me: () => apiRequest("/auth/me"),
  updateProfile: (payload) => apiRequest("/auth/me", { method: "PUT", body: payload }),
  changePassword: (payload) =>
    apiRequest("/auth/change-password", { method: "POST", body: payload }),
  getPreferences: () => apiRequest("/auth/preferences"),
  updatePreferences: (payload) =>
    apiRequest("/auth/preferences", { method: "PUT", body: payload }),

  // Geography & Destinations
  countries: () => apiRequest("/countries/"),
  states: (countryId) =>
    apiRequest(`/states/${countryId ? `?country_id=${countryId}` : ""}`),
  cities: (params = {}) => {
    const qs = new URLSearchParams(
      Object.entries(params).filter(([, v]) => v !== undefined && v !== "" && v !== null)
    ).toString();
    return apiRequest(`/cities/${qs ? `?${qs}` : ""}`);
  },
  categories: () => apiRequest("/destinations/categories"),
  featuredDestinations: () => apiRequest("/destinations/featured"),
  hiddenGems: () => apiRequest("/destinations/hidden-gems"),
  destinations: (params = {}) => {
    const qs = new URLSearchParams(
      Object.entries(params).filter(([, v]) => v !== undefined && v !== "" && v !== null)
    ).toString();
    return apiRequest(`/destinations/${qs ? `?${qs}` : ""}`);
  },
  destination: (id) => apiRequest(`/destinations/${id}`),
  nearbyDestinations: (id) => apiRequest(`/destinations/${id}/nearby`),
  createDestination: (payload) =>
    apiRequest("/destinations/", { method: "POST", body: payload }),
  updateDestination: (id, payload) =>
    apiRequest(`/destinations/${id}`, { method: "PUT", body: payload }),
  deleteDestination: (id) => apiRequest(`/destinations/${id}`, { method: "DELETE" }),

  // Trips & Itinerary
  trips: () => apiRequest("/trips/"),
  trip: (id) => apiRequest(`/trips/${id}`),
  createTrip: (payload) => apiRequest("/trips/", { method: "POST", body: payload }),
  updateTrip: (id, payload) => apiRequest(`/trips/${id}`, { method: "PUT", body: payload }),
  deleteTrip: (id) => apiRequest(`/trips/${id}`, { method: "DELETE" }),
  duplicateTrip: (id) => apiRequest(`/trips/${id}/duplicate`, { method: "POST" }),
  addTripDestination: (tripId, payload) =>
    apiRequest(`/trips/${tripId}/destinations`, { method: "POST", body: payload }),
  removeTripDestination: (tripId, tdId) =>
    apiRequest(`/trips/${tripId}/destinations/${tdId}`, { method: "DELETE" }),
  getItinerary: (tripId) => apiRequest(`/trips/${tripId}/itinerary`),
  addItineraryItem: (tripId, dayNum, payload) =>
    apiRequest(`/trips/${tripId}/itinerary/days/${dayNum}/items`, {
      method: "POST",
      body: payload,
    }),
  updateItineraryItem: (tripId, itemId, payload) =>
    apiRequest(`/trips/${tripId}/itinerary/items/${itemId}`, {
      method: "PUT",
      body: payload,
    }),
  deleteItineraryItem: (tripId, itemId) =>
    apiRequest(`/trips/${tripId}/itinerary/items/${itemId}`, { method: "DELETE" }),
  reorderItinerary: (tripId, dayNum, itemIds) =>
    apiRequest(`/trips/${tripId}/itinerary/days/${dayNum}/reorder`, {
      method: "PUT",
      body: { item_ids: itemIds },
    }),

  // Budget
  expenses: (tripId) => apiRequest(`/trips/${tripId}/expenses/`),
  budgetSummary: (tripId) => apiRequest(`/trips/${tripId}/expenses/summary`),
  addExpense: (tripId, payload) =>
    apiRequest(`/trips/${tripId}/expenses/`, { method: "POST", body: payload }),
  deleteExpense: (tripId, expId) =>
    apiRequest(`/trips/${tripId}/expenses/${expId}`, { method: "DELETE" }),
  toggleSettleSplit: (tripId, expId, splitId) =>
    apiRequest(`/trips/${tripId}/expenses/${expId}/splits/${splitId}/settle`, {
      method: "POST",
    }),

  // AI & What-If
  generateItinerary: (payload) =>
    apiRequest("/ai/generate-itinerary", { method: "POST", body: payload }),
  surpriseMe: (payload) => apiRequest("/ai/surprise-me", { method: "POST", body: payload }),
  chat: (payload) => apiRequest("/ai/chat", { method: "POST", body: payload }),
  chatSessions: () => apiRequest("/ai/chat/sessions"),
  chatHistory: (sessionId) =>
    apiRequest(`/ai/chat/history?session_id=${encodeURIComponent(sessionId)}`),

  // Weather, Routes & Currency
  weather: (params) => {
    const qs = new URLSearchParams(
      Object.entries(params).filter(([, v]) => v !== undefined && v !== null)
    ).toString();
    return apiRequest(`/weather?${qs}`);
  },
  calculateRoute: (waypoints, optimize = false) =>
    apiRequest("/routes/calculate", { method: "POST", body: { waypoints, optimize } }),
  tripRoute: (tripId, optimize = false) =>
    apiRequest(`/routes/trip/${tripId}?optimize=${optimize}`),
  currencyRates: (base = "INR") => apiRequest(`/currency/rates?base=${base}`),

  // Social
  savedDestinations: () => apiRequest("/saved-destinations"),
  saveDestination: (destinationId, notes = "") =>
    apiRequest("/saved-destinations", {
      method: "POST",
      body: { destination_id: destinationId, notes },
    }),
  unsaveDestination: (destinationId) =>
    apiRequest(`/saved-destinations/${destinationId}`, { method: "DELETE" }),
  destinationReviews: (destinationId) => apiRequest(`/reviews/destination/${destinationId}`),
  createReview: (payload) => apiRequest("/reviews", { method: "POST", body: payload }),
  deleteReview: (id) => apiRequest(`/reviews/${id}`, { method: "DELETE" }),
  submitReport: (payload) => apiRequest("/reports", { method: "POST", body: payload }),

  // Collaboration
  collaborators: (tripId) => apiRequest(`/trips/${tripId}/collaborators`),
  inviteCollaborator: (tripId, payload) =>
    apiRequest(`/trips/${tripId}/invitations`, { method: "POST", body: payload }),
  myInvitations: () => apiRequest("/invitations/me"),
  respondInvitation: (invId, action) =>
    apiRequest(`/invitations/${invId}/respond?action=${action}`, { method: "POST" }),
  removeCollaborator: (tripId, userId) =>
    apiRequest(`/trips/${tripId}/collaborators/${userId}`, { method: "DELETE" }),
  tripVotes: (tripId) => apiRequest(`/trips/${tripId}/votes`),
  castVote: (tripId, destinationId, vote) =>
    apiRequest(`/trips/${tripId}/votes`, {
      method: "POST",
      body: { destination_id: destinationId, vote },
    }),
  tripComments: (tripId) => apiRequest(`/trips/${tripId}/comments`),
  addComment: (tripId, content) =>
    apiRequest(`/trips/${tripId}/comments`, { method: "POST", body: { content } }),

  // Journal
  memories: () => apiRequest("/journal/"),
  createMemory: (formData) =>
    apiRequest("/journal/", { method: "POST", body: formData, isForm: true }),
  deleteMemory: (id) => apiRequest(`/journal/${id}`, { method: "DELETE" }),

  // Admin
  adminStats: () => apiRequest("/admin/stats"),
  adminUsers: () => apiRequest("/admin/users"),
  adminUpdateUser: (id, payload) =>
    apiRequest(`/admin/users/${id}`, { method: "PUT", body: payload }),
  adminReviews: () => apiRequest("/admin/reviews"),
  adminModerateReview: (id, status) =>
    apiRequest(`/admin/reviews/${id}/status?status=${status}`, { method: "PUT" }),
  adminReports: () => apiRequest("/admin/reports"),
  adminUpdateReport: (id, payload) =>
    apiRequest(`/admin/reports/${id}`, { method: "PUT", body: payload }),
};
