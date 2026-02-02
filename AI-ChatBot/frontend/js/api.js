const BASE_URL = "http://127.0.0.1:8000";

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
  const res = await apiFetch("/conversation/", { method: "GET" });
  return res;
}

// POST /conversation
async function createConversation(title) {
  const res = await apiFetch("/conversation/", {
    method: "POST",
    body: JSON.stringify({ title })
  });
  return res;
}

// DELETE /conversation/{conversationId}
async function deleteConversationAPI(conversationId) {
  const res = await apiFetch(`/conversation/${conversationId}`, {
    method: "DELETE",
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
async function streamAssistant(conversationId, message, parentMessageId) {
  const token = localStorage.getItem("access_token");

  // Build query string manually
  let url = `${BASE_URL}/stream/${conversationId}?message=${encodeURIComponent(message)}`;

  if (parentMessageId) {
    url += `&parent_message_id=${encodeURIComponent(parentMessageId)}`;
  }

  return await fetch(url, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
}


/* ---------- FILE UPLOAD API ---------- */

// POST /file/upload/{conversationId}
async function uploadConversationFiles(conversationId, files = []) {
  if (!files.length) return [];

  const token = localStorage.getItem("access_token");

  const formData = new FormData();

  // Append all files
  files.forEach((file) => {
    formData.append("files", file);
  });

  const response = await fetch(
    `${BASE_URL}/files/${conversationId}/upload`,
    {
      method: "POST",
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        // ❌ DO NOT set Content-Type manually
      },
      body: formData,
    }
  );

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || "File upload failed");
  }

  return response.json();
}

async function retrieveChunks(conversationId, question) {
  const token = localStorage.getItem("access_token");

  const res = await fetch(`${BASE_URL}/retrieve/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({
      query: question,
      conversation_id: conversationId,
      top_k: 5,
    }),
  });

  if (!res.ok) return null;

  const data = await res.json();

  if (data.status !== 200 || !Array.isArray(data.data)) {
    return null;
  }

  return data.data; // list of chunks
}
