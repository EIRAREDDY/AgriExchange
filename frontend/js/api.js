/* ============================================================
   AgriExchange - Shared Utilities (api.js)
   All API calls and helper functions go here.
   ============================================================ */

// ─── Configuration ────────────────────────────────────────────
// Detect environment and set API base URL
const isDevelopment = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
const API_BASE = isDevelopment ? "http://localhost:8000" : "https://agriexchange-api.railway.app";  // Update with your deployed backend URL

// ─── Token Management ─────────────────────────────────────────
function getToken() {
  return localStorage.getItem("agri_token");
}
function getUser() {
  const u = localStorage.getItem("agri_user");
  return u ? JSON.parse(u) : null;
}
function saveAuth(token, user) {
  localStorage.setItem("agri_token", token);
  localStorage.setItem("agri_user", JSON.stringify(user));
}
function clearAuth() {
  localStorage.removeItem("agri_token");
  localStorage.removeItem("agri_user");
}

// ─── Guard: Redirect if not logged in ─────────────────────────
function requireAuth() {
  if (!getToken()) {
    window.location.href = "../pages/login.html";
    return false;
  }
  return true;
}

// ─── Guard: Redirect if already logged in ─────────────────────
function requireGuest() {
  if (getToken()) {
    window.location.href = "dashboard.html";
  }
}

// ─── API Fetch Wrapper ─────────────────────────────────────────
/**
 * Makes an authenticated or unauthenticated API call.
 * @param {string} endpoint - API path like "/resources"
 * @param {string} method - "GET", "POST", "DELETE"
 * @param {object|null} body - Request body (will be JSON-stringified)
 * @param {boolean} auth - Whether to include auth token
 */
async function apiFetch(endpoint, method = "GET", body = null, auth = true) {
  const headers = { "Content-Type": "application/json" };
  if (auth && getToken()) {
    headers["Authorization"] = `Bearer ${getToken()}`;
  }

  const options = { method, headers };
  if (body) options.body = JSON.stringify(body);

  try {
    const res = await fetch(`${API_BASE}${endpoint}`, options);
    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.detail || "Something went wrong.");
    }
    return data;
  } catch (err) {
    if (err.message === "Failed to fetch") {
      throw new Error("Cannot connect to server. Is the backend running on port 8000?");
    }
    throw err;
  }
}

// ─── Toast Notifications ───────────────────────────────────────
let toastTimeout;
function showToast(message, isError = false) {
  let toast = document.getElementById("global-toast");
  if (!toast) {
    toast = document.createElement("div");
    toast.id = "global-toast";
    toast.className = "toast";
    document.body.appendChild(toast);
  }
  toast.textContent = message;
  toast.className = "toast" + (isError ? " error" : "");
  toast.classList.add("show");

  clearTimeout(toastTimeout);
  toastTimeout = setTimeout(() => toast.classList.remove("show"), 3500);
}

// ─── Helpers ───────────────────────────────────────────────────
function formatDate(dateStr) {
  if (!dateStr) return "—";
  return new Date(dateStr).toLocaleDateString("en-IN", {
    day: "numeric", month: "short", year: "numeric"
  });
}

function formatCurrency(amount) {
  return "₹" + parseFloat(amount || 0).toLocaleString("en-IN");
}

function starsHtml(rating) {
  const full = Math.round(rating || 0);
  const stars = "★".repeat(full) + "☆".repeat(5 - full);
  return `<span class="stars">${stars}</span> <small>${parseFloat(rating || 0).toFixed(1)}</small>`;
}

function getResourceEmoji(type) {
  const map = {
    grass: "🌾", crop_residue: "🌿", manure: "🪣",
    compost: "♻️", other: "📦"
  };
  return map[type] || "📦";
}

function logout() {
  clearAuth();
  showToast("Logged out successfully.");
  setTimeout(() => window.location.href = "../pages/login.html", 500);
}

// ─── Populate Sidebar/Nav with user info ───────────────────────
function populateUserUI() {
  const user = getUser();
  if (!user) return;

  const nameEl = document.getElementById("user-name");
  const roleEl = document.getElementById("user-role");
  const avatarEl = document.getElementById("user-avatar");

  if (nameEl) nameEl.textContent = user.name;
  if (roleEl) roleEl.textContent = user.role === "farmer" ? "🌾 Farmer" : "🐄 Animal Unit";
  if (avatarEl) avatarEl.textContent = user.name.charAt(0).toUpperCase();
}
