const BASE_URL = "http://127.0.0.1:8000"; // change if needed

async function apiFetch(endpoint, options = {}) {
  const token = localStorage.getItem("access_token");

  const headers = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const response = await fetch(`${BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || "API error");
  }

  if (response.status === 204) return null;

  return response.json();
}



// GET /conversation
async function getConversations() {
  const res = await apiFetch("/conversation", { method: "GET" });
  return res;
}

// POST /conversation
async function createConversation(title) {
  const res = await apiFetch("/conversation", {
    method: "POST",
    body: JSON.stringify({ title })
  });
  return res;
}

/* ---------- MESSAGE APIS ---------- */

// GET /message/{conversationId}/user/{userId}
async function getMessages(conversationId) {
  const res = await apiFetch(`/message/${conversationId}`, {
    method: "GET"
  });
  return res;
}

// POST /message/{conversationId}/send
async function sendMessage(conversationId, content) {
  const res = await apiFetch(`/message/${conversationId}/send`, {
    method: "POST",
    body: JSON.stringify({ content })
  });
  return res;
}

/* ---------- STREAM API ---------- */

// GET /stream/{conversationId}
function streamAssistant(conversationId) {
  const token = localStorage.getItem("access_token");

  return fetch(`${BASE_URL}/stream/${conversationId}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
}
