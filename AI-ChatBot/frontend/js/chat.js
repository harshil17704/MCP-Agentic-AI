document.addEventListener("DOMContentLoaded", () => {
  const state = {
    activeConversationId: null,
    userId: localStorage.getItem("user_id"),
  };

  const messagesDiv = document.getElementById("messages");

  function clearMessages() {
    messagesDiv.innerHTML = "";
  }

  function addUserMessage(text) {
    const div = document.createElement("div");
    div.className = "max-w-3xl ml-auto";
    div.innerHTML = `
    <div class="flex justify-end gap-3">
      <div class="bg-indigo-600 text-white p-4 rounded-xl shadow">
        <p>${text}</p>
      </div>
      <div class="w-8 h-8 bg-gray-300 rounded-full"></div>
    </div>
  `;
    messagesDiv.appendChild(div);
    scrollBottom();
  }

  function addAIMessage(text = "") {
    const div = document.createElement("div");
    div.className = "max-w-3xl";
    div.innerHTML = `
    <div class="flex gap-3">
      <div class="w-8 h-8 bg-indigo-600 rounded-full flex items-center justify-center text-white text-sm">AI</div>
      <div class="bg-white p-4 rounded-xl shadow">
        <p>${text}</p>
      </div>
      </div>
  `;
    messagesDiv.appendChild(div);
    scrollBottom();
    return div;
  }

  function scrollBottom() {
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
  }

  async function streamResponse(fetchResponse) {
    const reader = fetchResponse.body.getReader();
    const decoder = new TextDecoder("utf-8");

    const aiDiv = addAIMessage("");
    const p = aiDiv.querySelector("p");

    let buffer = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });

      const parts = buffer.split("\n\n");
      buffer = parts.pop();

      for (const part of parts) {
        if (part.startsWith("data: ")) {
          const json = JSON.parse(part.replace("data: ", ""));
          if (json.type === "token") {
            p.innerText += json.value;
          }
        }
      }
    }
  }

  const chatListDiv = document.getElementById("chatList");
  const userInput = document.getElementById("userInput");
  const sendBtn = document.getElementById("sendBtn");
  const newChatBtn = document.getElementById("newChatBtn");

  /* ---------- INIT ---------- */
  loadConversations();

  /* ---------- EVENT BINDINGS ---------- */
  sendBtn.addEventListener("click", handleSend);
  newChatBtn.addEventListener("click", handleNewChat);

  userInput.addEventListener("keydown", function (event) {
    if (event.key === "Enter") {
      event.preventDefault();
      handleSend();
    }
  });

  /* ---------- LOAD CONVERSATIONS ---------- */
  async function loadConversations() {
    const data = await getConversations();
    chatListDiv.innerHTML = "";

    data.data.forEach((conv) => {
      const div = document.createElement("div");
      div.className = "p-3 rounded-lg hover:bg-gray-100 cursor-pointer";
      div.innerHTML = `
    <p class="text-sm font-medium">${conv.title}</p>
    <p class="text-xs text-gray-400 truncate">${conv.last_message || ""}</p>
    `;

      div.onclick = () => openConversation(conv.id, div);
      chatListDiv.appendChild(div);
    });
  }

  /* ---------- OPEN CONVERSATION ---------- */
  async function openConversation(conversationId, el) {
    state.activeConversationId = conversationId;

    [...chatListDiv.children].forEach((c) => c.classList.remove("bg-gray-100"));
    el.classList.add("bg-gray-100");

    const messages = await getMessages(conversationId);

    clearMessages();

    messages.data.forEach((msg) => {
      msg.role === "user"
        ? addUserMessage(msg.content)
        : addAIMessage(msg.content);
    });
  }

  /* ---------- SEND MESSAGE ---------- */
  async function handleSend() {
    const text = userInput.value.trim();
    if (!text || !state.activeConversationId) return;

    addUserMessage(text);
    userInput.value = "";

    await sendMessage(state.activeConversationId, text);

    const streamRes = await streamAssistant(state.activeConversationId);

    if (!streamRes.ok) {
      const err = await streamRes.text();
      addAIMessage("Error: " + err);
      return;
    }

    await streamResponse(streamRes);
  }

  /* ---------- CREATE NEW CHAT ---------- */
  async function handleNewChat() {
    const title = prompt("Enter chat title");
    if (!title) return;

    const data = await createConversation(title);
    state.activeConversationId = data.id;

    clearMessages();
    loadConversations();
  }
});
