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

async function updateConversationTitle(conversationId, title) {
  const res = await apiFetch(`/conversation/${conversationId}`, {
    method: "PUT",
    body: JSON.stringify({ title }),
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

async function getConversationFiles(conversationId) {
  const res = await apiFetch(`/files/${conversationId}`, {
    method: "GET",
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

async function queryAgent(conversationId, query, forcedAgent = null) {
  const payload = {
    query,
    context: {
      conversation_id: conversationId,
    },
  };
  if (forcedAgent) {
    payload.context.agent_name = forcedAgent;
  }

  const res = await apiFetch("/agent/query", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  return res;
}

async function getAgentSuggestions(query = "", limit = 6) {
  const normalizedLimit = Math.max(1, Math.min(6, Number(limit) || 6));
  const encodedQuery = encodeURIComponent(query || "");
  const endpoint = `/agent/suggestions?query=${encodedQuery}&limit=${normalizedLimit}`;

  try {
    const res = await apiFetch(endpoint, { method: "GET" });
    const data = res?.data ?? res;
    if (Array.isArray(data)) {
      return data.slice(0, normalizedLimit);
    }
    if (Array.isArray(data?.suggestions)) {
      return data.suggestions.slice(0, normalizedLimit);
    }
  } catch (_) {
    return [];
  }

  return [];
}

/* ---------- STREAM API ---------- */

async function streamAssistant(conversationId, message, parentMessageId, forcedAgent = null) {
  const token = localStorage.getItem("access_token");
  const payload = {
    message,
    parent_message_id: parentMessageId,
  };
  if (forcedAgent) {
    payload.agent_name = forcedAgent;
  }

  const res = await fetch(`${BASE_URL}/stream/${conversationId}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    throw new Error(`Stream failed: ${res.status}`);
  }

  if (!res.body) {
    throw new Error("No stream body");
  }

  return res.body.getReader();
}



/* ---------- FILE UPLOAD API ---------- */

// POST /file/upload/{conversationId}
async function uploadConversationFiles(conversationId, files = [], parentMessageId) {
  if (!files.length) return [];

  const token = localStorage.getItem("access_token");

  const formData = new FormData();

  // Append all files
  files.forEach((file) => {
    formData.append("files", file);
  });
  let url = `${BASE_URL}/files/${conversationId}/upload`;
  if (parentMessageId) {
    url += `?parent_message_id=${encodeURIComponent(parentMessageId)}`;
  }

  const response = await fetch(url ,
    {
      method: "POST",
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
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

async function getFileStatus(fileId) {
  const res = await apiFetch(`/files/status/${fileId}`, {
    method: "GET",
  });
  return res;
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

  if (!res.ok) {
    console.error("Retrieve HTTP error:", res.status);
    return null;
  }

  const json = await res.json();
  console.log("RETRIEVE RESPONSE:", json);

  // THIS IS THE ONLY VALID CHECK
  if (!Array.isArray(json.data)) {
    console.error("json.data is not array", json.data);
    return null;
  }

  // normalize chunks
  return json.data.map(chunk => ({
    text: chunk.text,
    chunk_id: chunk.chunk_id,
    file_id: chunk.file_id,
  }));
}


async function waitUntilFilesReady(
  fileIds,
  timeoutMs = 8000,
  intervalMs = 400
) {
  const start = Date.now();

  while (Date.now() - start < timeoutMs) {
    const statuses = await Promise.all(
      fileIds.map(async (fileId) => {
        try {
          return await getFileStatus(fileId);
        } catch (error) {
          return { file_id: fileId, status: "failed", failed: true };
        }
      })
    );

    if (statuses.some((item) => item.failed)) {
      throw new Error("One or more files failed to process");
    }

    if (statuses.every((item) => item.ready)) {
      return statuses;
    }

    await new Promise(r => setTimeout(r, intervalMs));
  }

  return null;
}


async function generateFile(
  conversationId,
  prompt,
  parentMessageId
) {
  const token = localStorage.getItem("access_token");

  const res = await fetch(
    `${BASE_URL}/conversation/${conversationId}/files/generate` +
      (parentMessageId ? `?parent_message_id=${parentMessageId}` : ""),
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        prompt: prompt,
      }),
    }
  );

  if (!res.ok) {
    throw new Error(`File generation failed: ${res.status}`);
  }

  return await res.json();
}

async function previewGeneratedFile(conversationId, fileId) {
  const token = localStorage.getItem("access_token");

  const res = await fetch(
    `${BASE_URL}/files/${conversationId}/${fileId}/preview`,
    {
      method: "GET",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  if (!res.ok) {
    throw new Error("Failed to preview file");
  }

  const contentType = res.headers.get("content-type");

  // TEXT (JSON RESPONSE)
  if (contentType.includes("application/json")) {
    const data = await res.json();
    return {
      type: "text",
      filename: data.filename,
      content: data.preview,
    };
  }

  // BINARY (IMAGE / PDF)
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);

  return {
    type: "file",
    contentType,
    url,
  };
}

async function downloadGeneratedFile(conversationId, fileId) {
  const token = localStorage.getItem("access_token");

  const res = await fetch(
    `${BASE_URL}/files/${conversationId}/${fileId}/download`,
    {
      method: "GET",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  if (!res.ok) {
    throw new Error("Failed to download file");
  }

  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);

  const a = document.createElement("a");
  a.href = url;
  a.download = "";
  document.body.appendChild(a);
  a.click();

  a.remove();
  window.URL.revokeObjectURL(url);
}
