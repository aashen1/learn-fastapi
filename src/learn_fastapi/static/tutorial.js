/**
 * Learn FastAPI - Interactive Tutorial JavaScript
 *
 * Core functions for the "Try It" demo panels.
 * All API calls go to the same origin (this FastAPI app).
 */

// ── Theme Toggle ──────────────────────────────────────

function toggleTheme() {
  var current = document.documentElement.getAttribute("data-theme");
  var next = current === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", next);
  localStorage.setItem("theme", next);
}

// ── Token Management ──────────────────────────────────

function storeToken(token) {
  sessionStorage.setItem("learn_fastapi_token", token);
}

function getToken() {
  return sessionStorage.getItem("learn_fastapi_token");
}

function clearToken() {
  sessionStorage.removeItem("learn_fastapi_token");
}

// ── API Call ──────────────────────────────────────────

/**
 * Make an API call and display the result in a demo panel.
 *
 * @param {string} method - HTTP method (GET, POST, PUT, DELETE)
 * @param {string} url - API endpoint URL (relative, e.g. "/items/")
 * @param {object} [options] - Optional settings
 * @param {object} [options.body] - Request body (will be JSON-stringified)
 * @param {object} [options.headers] - Additional headers
 * @param {boolean} [options.auth] - If true, add Authorization header with stored JWT
 * @param {string} [options.panelId] - ID of the demo panel to update
 * @param {boolean} [options.formData] - If true, send body as FormData
 */
async function apiCall(method, url, options = {}) {
  const {
    body = null,
    headers = {},
    auth = false,
    panelId = null,
    formData = false,
  } = options;

  const panel = panelId ? document.getElementById(panelId) : null;
  const responseArea = panel ? panel.querySelector(".demo-response-body") : null;
  const statusArea = panel ? panel.querySelector(".demo-response-status") : null;
  const headersArea = panel ? panel.querySelector(".demo-response-headers-content") : null;

  // Show loading state
  if (responseArea) responseArea.textContent = "Loading...";
  if (statusArea) {
    statusArea.textContent = "...";
    statusArea.className = "demo-response-status";
  }

  // Build request
  const fetchHeaders = { ...headers };
  if (auth && getToken()) {
    fetchHeaders["Authorization"] = `Bearer ${getToken()}`;
  }
  if (!formData && body) {
    fetchHeaders["Content-Type"] = "application/json";
  }

  const fetchOptions = {
    method,
    headers: fetchHeaders,
  };
  if (body) {
    fetchOptions.body = formData ? body : JSON.stringify(body);
  }

  try {
    const response = await fetch(url, fetchOptions);
    const contentType = response.headers.get("content-type") || "";
    let responseBody;

    if (contentType.includes("application/json")) {
      responseBody = await response.json();
    } else {
      responseBody = await response.text();
    }

    // Update status
    if (statusArea) {
      statusArea.textContent = `${response.status} ${response.statusText}`;
      statusArea.className = "demo-response-status " +
        (response.ok ? "success" : response.status < 500 ? "warn" : "error");
    }

    // Update body
    if (responseArea) {
      responseArea.textContent = typeof responseBody === "object"
        ? JSON.stringify(responseBody, null, 2)
        : responseBody;
    }

    // Update headers
    if (headersArea) {
      const interestingHeaders = ["content-type", "x-process-time", "authorization"];
      const headerLines = [];
      response.headers.forEach((value, key) => {
        if (interestingHeaders.includes(key.toLowerCase())) {
          headerLines.push(`${key}: ${value}`);
        }
      });
      headersArea.textContent = headerLines.join("\n") || "(no notable headers)";
    }

    // Auto-store JWT token from login responses
    if (url.includes("/auth/token") && response.ok && responseBody.access_token) {
      storeToken(responseBody.access_token);
      updateAuthStatus();
    }

    return { response, body: responseBody };
  } catch (error) {
    if (statusArea) {
      statusArea.textContent = "Error";
      statusArea.className = "demo-response-status error";
    }
    if (responseArea) {
      responseArea.textContent = error.message;
    }
    return { response: null, body: null, error };
  }
}

// ── Auth Status ───────────────────────────────────────

function updateAuthStatus() {
  const token = getToken();
  document.querySelectorAll(".auth-status").forEach((el) => {
    if (token) {
      el.textContent = "Logged in (token stored)";
      el.className = "auth-status success";
    } else {
      el.textContent = "Not logged in";
      el.className = "auth-status";
    }
  });
}

// ── JSON Body Editor ──────────────────────────────────

/**
 * Read JSON from a textarea, return parsed object or null.
 */
function readJsonBody(textareaId) {
  const textarea = document.getElementById(textareaId);
  if (!textarea || !textarea.value.trim()) return null;
  try {
    return JSON.parse(textarea.value);
  } catch (e) {
    alert("Invalid JSON: " + e.message);
    return undefined; // signal parse error
  }
}

// ── WebSocket Demo ────────────────────────────────────

let wsConnection = null;

function wsConnect(url, messagesId) {
  const messagesEl = document.getElementById(messagesId);
  if (wsConnection) {
    wsConnection.close();
  }

  wsConnection = new WebSocket(url.startsWith("/") ? `ws://${location.host}${url}` : url);

  wsConnection.onopen = () => {
    messagesEl.innerHTML += '<div style="color:#49cc90">Connected</div>';
  };

  wsConnection.onmessage = (event) => {
    messagesEl.innerHTML += `<div>&lt; ${event.data}</div>`;
    messagesEl.scrollTop = messagesEl.scrollHeight;
  };

  wsConnection.onclose = () => {
    messagesEl.innerHTML += '<div style="color:#f93e3e">Disconnected</div>';
  };

  wsConnection.onerror = () => {
    messagesEl.innerHTML += '<div style="color:#f93e3e">Connection error</div>';
  };
}

function wsSend(message) {
  if (wsConnection && wsConnection.readyState === WebSocket.OPEN) {
    wsConnection.send(message);
  }
}

function wsDisconnect() {
  if (wsConnection) {
    wsConnection.close();
    wsConnection = null;
  }
}

// ── Init ──────────────────────────────────────────────

document.addEventListener("DOMContentLoaded", () => {
  var toggleBtn = document.getElementById("theme-toggle");
  if (toggleBtn) toggleBtn.addEventListener("click", toggleTheme);
  updateAuthStatus();
  // Re-highlight any dynamically added code blocks
  if (window.Prism) Prism.highlightAll();
});
