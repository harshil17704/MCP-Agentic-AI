// document.addEventListener("DOMContentLoaded", () => {
//   const state = {
//     activeConversationId: null,
//     userId: localStorage.getItem("user_id"),
//   };

//   const messagesDiv = document.getElementById("messages");

//   function clearMessages() {
//     messagesDiv.innerHTML = "";
//   }

//   function addUserMessage(text) {
//     const div = document.createElement("div");
//     div.className = "max-w-3xl ml-auto";
//     div.innerHTML = `
//     <div class="flex justify-end gap-3">
//       <div class="bg-indigo-600 text-white p-4 rounded-xl shadow">
//         <p>${text}</p>
//       </div>
//       <div class="w-8 h-8 bg-gray-300 rounded-full"></div>
//     </div>
//   `;
//     messagesDiv.appendChild(div);
//     scrollBottom();
//   }

//   function addAIMessage(text = "") {
//     const div = document.createElement("div");
//     div.className = "max-w-3xl";
//     div.innerHTML = `
//     <div class="flex gap-3">
//       <div class="w-8 h-8 bg-indigo-600 rounded-full flex items-center justify-center text-white text-sm">AI</div>
//       <div class="bg-white p-4 rounded-xl shadow">
//         <p>${text}</p>
//       </div>
//       </div>
//   `;
//     messagesDiv.appendChild(div);
//     scrollBottom();
//     return div;
//   }

//   function scrollBottom() {
//     messagesDiv.scrollTop = messagesDiv.scrollHeight;
//   }

//   async function streamResponse(fetchResponse) {
//     const reader = fetchResponse.body.getReader();
//     const decoder = new TextDecoder("utf-8");

//     const aiDiv = addAIMessage("");
//     const p = aiDiv.querySelector("p");

//     let buffer = "";

//     while (true) {
//       const { value, done } = await reader.read();
//       if (done) break;

//       buffer += decoder.decode(value, { stream: true });

//       const parts = buffer.split("\n\n");
//       buffer = parts.pop();

//       for (const part of parts) {
//         if (part.startsWith("data: ")) {
//           const json = JSON.parse(part.replace("data: ", ""));
//           if (json.type === "token") {
//             p.innerText += json.value;
//           }
//         }
//       }
//     }
//   }

//   const chatListDiv = document.getElementById("chatList");
//   const userInput = document.getElementById("userInput");
//   const sendBtn = document.getElementById("sendBtn");
//   const newChatBtn = document.getElementById("newChatBtn");

//   /* ---------- INIT ---------- */
//   loadConversations();

//   /* ---------- EVENT BINDINGS ---------- */
//   sendBtn.addEventListener("click", handleSend);
//   newChatBtn.addEventListener("click", handleNewChat);

//   userInput.addEventListener("keydown", function (event) {
//     if (event.key === "Enter") {
//       event.preventDefault();
//       handleSend();
//     }
//   });

//   /* ---------- LOAD CONVERSATIONS ---------- */
//   async function loadConversations() {
//     const data = await getConversations();
//     chatListDiv.innerHTML = "";

//     data.data.forEach((conv) => {
//       const div = document.createElement("div");
//       div.className = "p-3 rounded-lg hover:bg-gray-100 cursor-pointer";
//       div.innerHTML = `
//     <p class="text-sm font-medium">${conv.title}</p>
//     <p class="text-xs text-gray-400 truncate">${conv.last_message || ""}</p>
//     `;

//       div.onclick = () => openConversation(conv.id, div);
//       chatListDiv.appendChild(div);
//     });
//   }

//   /* ---------- OPEN CONVERSATION ---------- */
//   async function openConversation(conversationId, el) {
//     state.activeConversationId = conversationId;

//     [...chatListDiv.children].forEach((c) => c.classList.remove("bg-gray-100"));
//     el.classList.add("bg-gray-100");

//     const messages = await getMessages(conversationId);

//     clearMessages();

//     messages.data.forEach((msg) => {
//       msg.role === "user"
//         ? addUserMessage(msg.content)
//         : addAIMessage(msg.content);
//     });
//   }

//   /* ---------- SEND MESSAGE ---------- */
//   async function handleSend() {
//     const text = userInput.value.trim();
//     if (!text || !state.activeConversationId) return;

//     addUserMessage(text);
//     userInput.value = "";

//     await sendMessage(state.activeConversationId, text);

//     const streamRes = await streamAssistant(state.activeConversationId);

//     if (!streamRes.ok) {
//       const err = await streamRes.text();
//       addAIMessage("Error: " + err);
//       return;
//     }

//     await streamResponse(streamRes);
//   }

//   /* ---------- CREATE NEW CHAT ---------- */
//   async function handleNewChat() {
//     const title = prompt("Enter chat title");
//     if (!title) return;

//     const data = await createConversation(title);
//     state.activeConversationId = data.id;

//     clearMessages();
//     loadConversations();
//   }
// });


document.addEventListener("DOMContentLoaded", () => {

  window.toggleUserPopup = toggleUserPopup;
  window.handleLogout = handleLogout;
  window.closeLogoutModal = closeLogoutModal;

  let popupOpen = false;

  function toggleUserPopup() {
    popupOpen ? closeUserPopup() : openUserPopup();
  }

  function openUserPopup() {
    const popup   = document.getElementById('userPopup');
    const chevron = document.getElementById('userChevron');
    popup.style.display = 'block';
    popup.classList.add('visible');
    chevron.style.transform = 'rotate(180deg)';
    popupOpen = true;
    setTimeout(() => document.addEventListener('click', closeOnOutsideClick), 0);
  }

  function closeUserPopup() {
    const popup   = document.getElementById('userPopup');
    const chevron = document.getElementById('userChevron');
    popup.style.display = 'none';
    popup.classList.remove('visible');
    chevron.style.transform = 'rotate(0deg)';
    popupOpen = false;
    document.removeEventListener('click', closeOnOutsideClick);
  }

  function closeOnOutsideClick(e) {
    const popup = document.getElementById('userPopup');
    const btn   = document.getElementById('userProfileBtn');
    if (!popup.contains(e.target) && !btn.contains(e.target)) {
      closeUserPopup();
    }
  }

  function handleLogout() {
    closeUserPopup();
    document.getElementById('logoutModal').classList.remove('hidden');
  }

  function closeLogoutModal() {
    document.getElementById('logoutModal').classList.add('hidden');
  }

  const state = {
    activeConversationId: null,
    userId: localStorage.getItem("user_id"),
  };
  let conversationIdToDelete = null;

  const messagesDiv = document.getElementById("messages");
  const welcomeMessage = document.getElementById("welcomeMessage");
  const generateFileCheckbox = document.getElementById("generateFileCheckbox");



  function renderMarkdown(text) {
    const html = marked.parse(text || "");
    return DOMPurify.sanitize(html);
  }


  function clearMessages() {
    messagesDiv.innerHTML = "";
    showWelcomeMessage();
  }

  function showWelcomeMessage() {
    if (welcomeMessage) {
      welcomeMessage.style.display = "flex";
    }
  }

  function hideWelcomeMessage() {
    if (welcomeMessage) {
      welcomeMessage.style.display = "none";
    }
  }

  function addUserMessage(text) {
    hideWelcomeMessage();
    const div = document.createElement("div");
    div.className = "max-w-3xl ml-auto fade-in";
    div.innerHTML = `
    <div class="flex justify-end gap-3">
      <div class="bg-gradient-to-r from-blue-600 to-indigo-600 text-white p-4 rounded-2xl shadow-lg max-w-lg">
        <p class="text-sm leading-relaxed">${escapeHtml(text)}</p>
      </div>
      <div class="w-10 h-10 bg-gradient-to-br from-blue-400 to-indigo-500 rounded-full flex items-center justify-center text-white font-semibold shadow-md flex-shrink-0">
        U
      </div>
    </div>
  `;
    messagesDiv.appendChild(div);
    scrollBottom();
    return div;
  }

  function addAIMessage(text = "") {
    hideWelcomeMessage();
    const div = document.createElement("div");
    div.className = "max-w-3xl fade-in";
    div.innerHTML = `
    <div class="flex gap-3">
      <div class="w-10 h-10 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full flex items-center justify-center text-white font-bold shadow-md flex-shrink-0">
        AI
      </div>
      <div class="bg-white/80 backdrop-blur-sm p-4 rounded-2xl shadow-lg border border-blue-100 max-w-lg">
        <div class="prose prose-sm max-w-none ai-response">
          ${renderMarkdown(text)}
        </div>
      </div>
    </div>
  `;
    messagesDiv.appendChild(div);
    enhanceCodeBlocks(div);
    scrollBottom();
    return div;
  }

  function addTypingIndicator() {
    hideWelcomeMessage();
    const div = document.createElement("div");
    div.className = "max-w-3xl fade-in";
    div.id = "typingIndicator";
    div.innerHTML = `
    <div class="flex gap-3">
      <div class="w-10 h-10 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full flex items-center justify-center text-white font-bold shadow-md flex-shrink-0">
        AI
      </div>
      <div class="bg-white/80 backdrop-blur-sm p-4 rounded-2xl shadow-lg border border-blue-100">
        <div class="typing-indicator flex gap-1">
          <span class="w-2 h-2 bg-blue-600 rounded-full"></span>
          <span class="w-2 h-2 bg-blue-600 rounded-full"></span>
          <span class="w-2 h-2 bg-blue-600 rounded-full"></span>
        </div>
      </div>
    </div>
  `;
    messagesDiv.appendChild(div);
    scrollBottom();
    return div;
  }

  function removeTypingIndicator() {
    const indicator = document.getElementById("typingIndicator");
    if (indicator) {
      indicator.remove();
    }
  }

  function enhanceCodeBlocks(container) {
    const codeBlocks = container.querySelectorAll("pre");

    codeBlocks.forEach((pre) => {
      // Avoid duplicate buttons
      if (pre.querySelector(".copy-btn")) return;

      pre.style.position = "relative";

      const button = document.createElement("button");
      button.innerText = "Copy";
      button.className =
        "copy-btn absolute top-2 right-2 text-xs px-2 py-1 rounded bg-blue-600 text-white hover:bg-blue-700 transition";

      button.onclick = () => {
        const code = pre.querySelector("code")?.innerText || "";
        navigator.clipboard.writeText(code);

        button.innerText = "Copied!";
        setTimeout(() => (button.innerText = "Copy"), 1500);
      };

      pre.appendChild(button);
    });
  }



  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  function scrollBottom() {
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
  }

  function groupFilesByParent(files) {
    const map = new Map();

    files.forEach((file) => {
      if (!file.parent_message_id) return;

      if (!map.has(file.parent_message_id)) {
        map.set(file.parent_message_id, []);
      }
      map.get(file.parent_message_id).push(file);
    });

    return map;
  }
  window.toggleFileMenu = function (event, fileId) {
    event.stopPropagation();

    // Close other open menus
    document.querySelectorAll(".file-dropdown").forEach((menu) => {
      if (menu.id !== `file-menu-${fileId}`) {
        menu.classList.add("hidden");
      }
    });

    const menu = document.getElementById(`file-menu-${fileId}`);
    if (menu) {
      menu.classList.toggle("hidden");
    }
  };
  document.addEventListener("click", function () {
    document.querySelectorAll(".file-dropdown").forEach((menu) => {
      menu.classList.add("hidden");
    });
  });

  function openFilePreviewModal(title, content, contentType = "text") {
    const modal = document.getElementById("filePreviewModal");
    const titleEl = document.getElementById("previewTitle");
    const contentEl = document.getElementById("previewContent");

    titleEl.innerText = title;
    contentEl.innerHTML = "";

    if (contentType === "text") {
      contentEl.innerText = content;
    }
    else if (contentType.startsWith("image")) {
      const img = document.createElement("img");
      img.src = content;
      img.style.maxWidth = "100%";
      contentEl.appendChild(img);
    }
    else if (contentType === "application/pdf") {
      const iframe = document.createElement("iframe");
      iframe.src = content;
      iframe.style.width = "100%";
      iframe.style.height = "500px";
      contentEl.appendChild(iframe);
    }
    else {
      contentEl.innerText = "Preview not supported";
    }

    modal.classList.remove("hidden");
    modal.classList.add("flex");
  }

  window.closeFilePreviewModal = function () {
    const modal = document.getElementById("filePreviewModal");
    modal.classList.add("hidden");
    modal.classList.remove("flex");
  };

  document.getElementById("filePreviewModal")
    .addEventListener("click", function (e) {
      if (e.target.id === "filePreviewModal") {
        closeFilePreviewModal();
      }
    });


  window.handleFilePreview = async function (fileId) {
    try {
      const conversationId = state.activeConversationId;

      const result = await previewGeneratedFile(conversationId, fileId);

      if (result.type === "text") {
        openFilePreviewModal(result.filename, result.content, "text");
      } else {
        openFilePreviewModal(fileId, result.url, result.contentType);
      }

    } catch (err) {
      console.error(err);
      showToast("Failed to preview file", "error");
    }
  };

  window.handleFileDownload = function (fileId) {
    try {
      const conversationId = state.activeConversationId;
      downloadGeneratedFile(conversationId, fileId);
    } catch (err) {
      console.error(err);
      showToast("Failed to download file", "error");
    }
  };


  function createFileCard(file) {
    const card = document.createElement("div");

    card.style.cssText = `
      display: inline-flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-top: 8px;
      padding: 10px 12px;
      background: #eef2ff;
      border: 1px solid #c7d2fe;
      border-radius: 14px;
      max-width: 360px;
      width: fit-content;
      min-width: 0;
      box-sizing: border-box;
      position: relative;
    `;

    card.innerHTML = `
      <div style="display:flex;align-items:center;gap:10px;min-width:0;flex:1;">
        <div style="
          flex-shrink:0;
          width:32px;height:32px;
          background:#c7d2fe;
          border-radius:8px;
          display:flex;align-items:center;justify-content:center;
        ">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none"
            stroke="#3730a3" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
          </svg>
        </div>
        <div style="min-width:0;overflow:hidden;">
          <p style="
            margin:0;
            font-size:13px;font-weight:600;
            color:#3730a3;
            white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
            max-width:200px;
          ">${escapeHtml(file.filename)}</p>
          <p style="margin:2px 0 0;font-size:11px;color:#818cf8;">
            ${file.extension.toUpperCase()} &bull; ${file.status}
          </p>
        </div>
      </div>

      <div style="position:relative;flex-shrink:0;margin-left:4px;">
        <button
          class="file-kebab-btn"
          onclick="toggleFileMenu(event, '${file.id}')"
          style="
            width:28px;height:28px;
            border:none;background:transparent;cursor:pointer;
            border-radius:8px;
            display:flex;align-items:center;justify-content:center;
            padding:0;
          "
          onmouseenter="this.style.background='#c7d2fe'"
          onmouseleave="this.style.background='transparent'"
        >
          <svg width="14" height="14" fill="#4f46e5" viewBox="0 0 24 24">
            <circle cx="12" cy="5" r="2"/>
            <circle cx="12" cy="12" r="2"/>
            <circle cx="12" cy="19" r="2"/>
          </svg>
        </button>

        <div
          id="file-menu-${file.id}"
          class="file-dropdown hidden"
          style="
            position:absolute;right:0;top:32px;
            width:120px;
            background:#ffffff;
            border:1px solid #e0e7ff;
            border-radius:10px;
            overflow:hidden;
            z-index:999;
          "
        >
          <button
            class="w-full px-4 py-2 text-sm text-left hover:bg-gray-100"
            onclick="handleFilePreview('${file.id}')"
            style="
              width:100%;padding:9px 14px;
              text-align:left;font-size:13px;
              color:#3730a3;background:transparent;
              border:none;cursor:pointer;display:block;
            "
            onmouseenter="this.style.background='#eef2ff'"
            onmouseleave="this.style.background='transparent'"
          >Preview</button>
          <div style="height:1px;background:#e0e7ff;"></div>
          <button
            class="w-full px-4 py-2 text-sm text-left hover:bg-gray-100"
            onclick="handleFileDownload('${file.id}')"
            style="
              width:100%;padding:9px 14px;
              text-align:left;font-size:13px;
              color:#3730a3;background:transparent;
              border:none;cursor:pointer;display:block;
            "
            onmouseenter="this.style.background='#eef2ff'"
            onmouseleave="this.style.background='transparent'"
          >Download</button>
        </div>
      </div>
    `;

    return card;
  }


  function renderFilesAboveMessage(messageDiv, files) {
    if (!files.length) return;

    const container = document.createElement("div");
    // Match user message alignment: max-w-3xl ml-auto, right-aligned
    container.style.cssText = `
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      gap: 6px;
      margin-bottom: 6px;
      padding-right: 52px;
      max-width: 100%;
    `;

    files.forEach((file) => {
      container.appendChild(createFileCard(file));
    });

    messageDiv.parentNode.insertBefore(container, messageDiv);
  }

  function renderFilesBelowMessage(messageDiv, files) {
    if (!files.length) return;

    const container = document.createElement("div");
    // 52px left padding = 40px avatar + 12px gap, matching the AI bubble indent
    container.style.cssText = "margin-top:6px; padding-left:52px; display:block; flex-direction:column; gap:8px;";

    files.forEach((file) => {
      container.appendChild(createFileCard(file));
    });

    // Insert AFTER messageDiv, not inside it
    messageDiv.parentNode.insertBefore(container, messageDiv.nextSibling);
  }



  // async function streamResponse(fetchResponse) {
  //   const reader = fetchResponse.body.getReader();
  //   const decoder = new TextDecoder("utf-8");

  //   removeTypingIndicator();

  //   let buffer = "";

  //   while (true) {
  //     const { value, done } = await reader.read();
  //     if (done) break;

  //     buffer += decoder.decode(value, { stream: true });

  //     const parts = buffer.split("\n\n");
  //     buffer = parts.pop();

  //     for (const part of parts) {
  //       if (part.startsWith("data: ")) {
  //         const json = JSON.parse(part.replace("data: ", ""));
  //         if (json.type === "token") {
  //           p.innerText += json.value;
  //           scrollBottom();
  //         }
  //       }
  //     }
  //   }
  // }

  const chatListDiv = document.getElementById("chatList");
  const userInput = document.getElementById("userInput");
  const sendBtn = document.getElementById("sendBtn");
  const newChatBtn = document.getElementById("newChatBtn");

  /* ---------- INIT ---------- */
  loadConversations();

  /* ---------- EVENT BINDINGS ---------- */
  sendBtn.addEventListener("click", handleSend);
  newChatBtn.addEventListener("click", openNewChatModal);

  userInput.addEventListener("keydown", function (event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSend();
    }
  });

  // Character counter
  const charCounter = document.getElementById("charCounter");
  const MAX_CHARS = 4000;
  userInput.addEventListener("input", function () {
    const len = userInput.value.length;
    charCounter.textContent = `${len} / ${MAX_CHARS}`;
    charCounter.classList.toggle("text-red-500", len > MAX_CHARS * 0.9);
    charCounter.classList.toggle("text-gray-400", len <= MAX_CHARS * 0.9);
  });

  // Quick prompt: fill input and focus
  window.useQuickPrompt = function (text) {
    userInput.value = text;
    userInput.focus();
    userInput.dispatchEvent(new Event("input"));
    // Move cursor to end
    userInput.setSelectionRange(text.length, text.length);
  };

  // Search / filter conversations
  const chatSearch = document.getElementById("chatSearch");
  chatSearch.addEventListener("input", function () {
    const query = chatSearch.value.trim().toLowerCase();
    document.querySelectorAll("#chatList .chat-item").forEach((item) => {
      const title = item.querySelector("p")?.textContent?.toLowerCase() || "";
      const group = item.closest(".conv-group");
      item.style.display = title.includes(query) ? "" : "none";
    });
    // Hide group headers with no visible children
    document.querySelectorAll(".conv-group-header").forEach((header) => {
      const group = header.nextElementSibling;
      if (!group) return;
      const anyVisible = Array.from(group.querySelectorAll(".chat-item")).some(
        (el) => el.style.display !== "none"
      );
      header.style.display = anyVisible ? "" : "none";
    });
  });

  // Close dropdown when clicking outside
  document.addEventListener("click", function (event) {
    if (!event.target.closest(".kebab-btn")) {
      const dropdowns = document.querySelectorAll(".dropdown-menu");
      dropdowns.forEach((dropdown) => dropdown.classList.remove("show"));
    }
  });

  /* ---------- LOAD CONVERSATIONS ---------- */
  async function loadConversations() {
    try {
      const data = await getConversations();
      chatListDiv.innerHTML = "";

      if (!data.data || data.data.length === 0) {
        chatListDiv.innerHTML = `
          <div class="text-center py-8 px-4">
            <p class="text-sm text-gray-500">No conversations yet</p>
            <p class="text-xs text-gray-400 mt-1">Click "New Conversation" to start</p>
          </div>
        `;
        return;
      }

      // Group by time
      const now = new Date();
      const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate());
      const startOfYesterday = new Date(startOfToday);
      startOfYesterday.setDate(startOfToday.getDate() - 1);

      const groups = { Today: [], Yesterday: [], Earlier: [] };

      data.data.forEach((conv) => {
        const updated = conv.updated_at ? new Date(conv.updated_at) : new Date(0);
        if (updated >= startOfToday) groups["Today"].push(conv);
        else if (updated >= startOfYesterday) groups["Yesterday"].push(conv);
        else groups["Earlier"].push(conv);
      });

      Object.entries(groups).forEach(([label, convs]) => {
        if (!convs.length) return;

        // Group header
        const header = document.createElement("p");
        header.className = "conv-group-header text-xs font-semibold text-gray-400 uppercase tracking-wider px-2 pt-3 pb-1";
        header.textContent = label;
        chatListDiv.appendChild(header);

        const groupDiv = document.createElement("div");
        groupDiv.className = "conv-group space-y-1";

        convs.forEach((conv) => {
          const div = document.createElement("div");
          div.className =
            "chat-item relative p-3 rounded-xl hover:bg-blue-50 cursor-pointer transition-all duration-200 group border border-transparent hover:border-blue-200";

          // Format timestamp
          const updatedDate = conv.updated_at ? new Date(conv.updated_at) : null;
          const timeStr = updatedDate
            ? updatedDate.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })
            : "";

          div.innerHTML = `
            <div class="pr-8">
              <p class="text-sm font-semibold text-gray-900 truncate">${escapeHtml(conv.title)}</p>
              ${timeStr ? `<p class="text-xs text-gray-400 mt-0.5">${timeStr}</p>` : ""}
            </div>

            <div class="kebab-menu">
              <button onclick="toggleDropdown(event, '${conv.id}')" class="kebab-btn p-2 hover:bg-blue-100 rounded-lg transition">
                <svg class="w-4 h-4 text-gray-600" fill="currentColor" viewBox="0 0 24 24">
                  <circle cx="12" cy="5" r="2"></circle>
                  <circle cx="12" cy="12" r="2"></circle>
                  <circle cx="12" cy="19" r="2"></circle>
                </svg>
              </button>
              <div id="dropdown-${conv.id}" class="dropdown-menu">
                <button onclick="renameConversation('${conv.id}')" class="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-blue-50 rounded-t-lg transition flex items-center gap-2">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/>
                  </svg>
                  Rename
                </button>
                <button onclick="deleteConversation('${conv.id}')" class="w-full text-left px-4 py-2 text-sm text-red-600 hover:bg-red-50 rounded-b-lg transition flex items-center gap-2">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path>
                  </svg>
                  Delete
                </button>
              </div>
            </div>
          `;

          div.onclick = (e) => {
            if (!e.target.closest(".kebab-menu")) {
              openConversation(conv.id, div);
            }
          };
          groupDiv.appendChild(div);
        });

        chatListDiv.appendChild(groupDiv);
      });

    } catch (error) {
      showToast("Failed to load conversations", "error");
      console.error("Error loading conversations:", error);
    }
  }

  /* ---------- TOGGLE DROPDOWN ---------- */
  window.toggleDropdown = function (event, convId) {
    event.stopPropagation();
    const dropdown = document.getElementById(`dropdown-${convId}`);
    const allDropdowns = document.querySelectorAll(".dropdown-menu");

    allDropdowns.forEach((d) => {
      if (d !== dropdown) {
        d.classList.remove("show");
      }
    });

    dropdown.classList.toggle("show");
  };

  /* ---------- RENAME CONVERSATION ---------- */
  window.renameConversation = function (convId) {
    // Close dropdown first
    document.querySelectorAll(".dropdown-menu").forEach((d) => d.classList.remove("show"));

    // Find the current title from the DOM
    const convItem = document.querySelector(`#dropdown-${convId}`)?.closest(".chat-item");
    const currentTitle = convItem?.querySelector("p")?.textContent?.trim() || "";

    // Pre-fill modal input and open it
    const titleInput = document.getElementById("chatTitleInput");
    titleInput.value = currentTitle;
    const modal = document.getElementById("newChatModal");
    modal.dataset.renameId = convId; // mark as rename mode
    modal.querySelector("h3").textContent = "Rename Conversation";
    modal.classList.remove("hidden");
    titleInput.focus();
    titleInput.select();
  };

  /* ---------- DELETE CONVERSATION ---------- */
  window.deleteConversation = async function (convId) {
    conversationIdToDelete = convId;
    openDeleteModal();
  };

  function openDeleteModal() {
    document.getElementById("deleteChatModal").classList.remove("hidden");
  }

  window.closeDeleteModal = function () {
    document.getElementById("deleteChatModal").classList.add("hidden");
    conversationIdToDelete = null;
  };

  document.getElementById("confirmDeleteBtn").addEventListener("click", async () => {
    if (!conversationIdToDelete) return;

    try {
      await deleteConversationAPI(conversationIdToDelete);

      showToast("Conversation deleted successfully", "success");

      if (state.activeConversationId === conversationIdToDelete) {
        state.activeConversationId = null;
        clearMessages();
        resetFileState();
      }

      closeDeleteModal();
      await loadConversations();

    } catch (error) {
      showToast("Failed to delete conversation", "error");
      console.error(error);
    }
  });


  /* ---------- OPEN CONVERSATION ---------- */
  async function openConversation(conversationId, el) {
    try {
      resetFileState();
      state.activeConversationId = conversationId;

      // Clear highlight from ALL chat items (they are nested inside group divs now)
      chatListDiv.querySelectorAll(".chat-item").forEach((c) => {
        c.classList.remove("bg-blue-100", "border-blue-400", "bg-blue-50", "border-blue-200");
        c.classList.add("border-transparent");
      });

      // Highlight the active one
      if (el) {
        el.classList.add("bg-blue-100", "border-blue-400");
        el.classList.remove("border-transparent", "bg-blue-50", "border-blue-200");
      }

      const messagesRes = await getMessages(conversationId);
      const filesRes = await getConversationFiles(conversationId);

      const messages = messagesRes.data || [];
      const files = filesRes.data || [];

      if (!messages || messages.length === 0) {
        showWelcomeMessage();
        return;
      }
      const filesByParent = groupFilesByParent(files);

      messagesDiv.innerHTML = "";
      hideWelcomeMessage();

      messages.forEach((msg) => {
        let messageDiv;

        if (msg.role === "user") {
          messageDiv = addUserMessage(msg.content);
          const relatedFiles = filesByParent.get(msg.id) || [];
          renderFilesAboveMessage(messageDiv, relatedFiles);
        } else {
          messageDiv = addAIMessage(msg.content);
          const relatedFiles = filesByParent.get(msg.id) || [];
          renderFilesBelowMessage(messageDiv, relatedFiles);
        }
      });

    } catch (error) {
      showToast("Failed to load messages", "error");
      console.error("Error opening conversation:", error);
    }
  }

  // Wait until files are linked to parentMessageId
  async function waitForFilesToLink(conversationId, parentMessageId) {
    const MAX_RETRIES = 10;
    const DELAY = 300; // ms
    for (let i = 0; i < MAX_RETRIES; i++) {
      const res = await getConversationFiles(conversationId);
      const files = res.data || [];
      if (files.some(f => f.parent_message_id === parentMessageId)) return true;
      await new Promise(r => setTimeout(r, DELAY));
    }
    return false;
  }



  /* ---------- SEND MESSAGE ---------- */
  // async function handleSend() {
  //   const text = userInput.value.trim();

  //   if (!text || !state.activeConversationId) {
  //     if (!state.activeConversationId) {
  //       showToast("Please select or create a conversation first", "warning");
  //     }
  //     return;
  //   }

  //   addUserMessage(text);
  //   userInput.value = "";

  //   addTypingIndicator();

  //   try {
  //     // 1️⃣ Save user message (fetch)
  //     await sendMessage(state.activeConversationId, text);

  //     // 2️⃣ Start SSE (NO await, NO fetch checks)
  //     const eventSource = streamAssistant(
  //       state.activeConversationId,
  //       text
  //     );

  //     let assistantText = "";

  //     eventSource.onmessage = (event) => {
  //       assistantText += event.data;
  //       updateStreamingAIMessage(assistantText);
  //       scrollBottom();
  //     };

  //     eventSource.onerror = () => {
  //       eventSource.close();
  //       removeTypingIndicator();
  //       loadConversations();
  //     };

  //   } catch (err) {
  //     removeTypingIndicator();
  //     showToast("Failed to send message", "error");
  //     console.error(err);
  //   }
  // }
  // ==========================================================
  // async function handleSend() {
  //   const text = userInput.value.trim();

  //   if (!text || !state.activeConversationId) {
  //     if (!state.activeConversationId) {
  //       showToast("Please select or create a conversation first", "warning");
  //     }
  //     return;
  //   }

  //   // 1️⃣ Show user message instantly
  //   addUserMessage(text);
  //   userInput.value = "";

  //   // 2️⃣ Add empty AI message + loader
  //   addTypingIndicator();
  //   const aiMessageDiv = addAIMessage("");
  //   const aiParagraph = aiMessageDiv.querySelector(".ai-response");
  //   let aiTextSoFar = "";
  //   // 📎 Upload files first (if any)
  //   let filesWereUploaded = false;
  //   if (selectedFiles.length) {
  //     await uploadConversationFiles(
  //       state.activeConversationId,
  //       selectedFiles
  //     );
  //     selectedFiles = [];
  //     renderFilePreview();
  //     filesWereUploaded = true;
  //   }

  //   try {
  //     // 3️⃣ Save user message (DB) — KEEP ORIGINAL TEXT
  //     const userMessage = await sendMessage(state.activeConversationId, text);

  //     // 🔥 4️⃣ FRONTEND RETRIEVAL (ONLY IF FILES EXIST)
  //     let finalPrompt = text;

  //     if (filesWereUploaded) {
  //       try {
  //         const chunks = await retrieveChunks(
  //           state.activeConversationId,
  //           text
  //         );
  //         // 🔍 DEBUG LOGS — START
  //         console.log("📦 Retrieved chunks raw:", chunks);

  //         if (chunks && chunks.length > 0) {
  //           console.log(`✅ Retrieved ${chunks.length} chunks`);
  //           chunks.forEach((chunk, index) => {
  //             console.log(
  //               `🧩 Chunk ${index + 1}:`,
  //               chunk.text?.slice(0, 200) // preview first 200 chars
  //             );
  //           });
  //         } else {
  //           console.log("❌ No chunks retrieved");
  //         }
  //         // 🔍 DEBUG LOGS — END

  //         if (chunks && chunks.length > 0) {
  //           const topChunks = chunks.slice(0, 2);
  //           const context = topChunks
  //             .map((chunk, i) => `[Context ${i + 1}]\n${chunk.text}`)
  //             .join("\n\n");

  //           finalPrompt = `
  //             You are an AI assistant.
  //             Answer ONLY using the context below.
  //             If the answer is not present, say you do not know.

  //             Context:
  //             ${context}

  //             Question:
  //             ${text}`.trim();

  //           console.log("📚 Context injected from retrieved chunks");
  //         } else {
  //           console.log("ℹ️ No relevant chunks found");
  //         }
  //       } catch (err) {
  //         console.warn("Retrieval failed, falling back to normal prompt", err);
  //       }
  //     }
  //     console.log("🧠 FINAL PROMPT SENT TO AI:\n", finalPrompt);

  //     // 5️⃣ Start streaming fetch (UNCHANGED LOGIC)
  //     const response = await streamAssistant(
  //       state.activeConversationId,
  //       finalPrompt,
  //       userMessage.data.id
  //     );

  //     if (!response.ok) {
  //       removeTypingIndicator();
  //       addAIMessage("Failed to get AI response");
  //       return;
  //     }

  //     const reader = response.body.getReader();
  //     const decoder = new TextDecoder("utf-8");
  //     let buffer = "";

  //     while (true) {
  //       const { value, done } = await reader.read();
  //       if (done) break;

  //       buffer += decoder.decode(value, { stream: true });

  //       const parts = buffer.split("\n\n");
  //       buffer = parts.pop();

  //       for (const part of parts) {
  //         if (part.startsWith("data: ")) {
  //           const json = JSON.parse(part.replace("data: ", ""));
  //           if (json.type === "token") {
  //             aiTextSoFar += json.value;
  //             aiParagraph.innerHTML = renderMarkdown(aiTextSoFar);
  //             enhanceCodeBlocks(aiMessageDiv);
  //             scrollBottom();
  //           }else if (json.type === "done") {
  //               removeTypingIndicator(); // stop loader
  //           }
  //         }
  //       }
  //     }
  //     // removeTypingIndicator();
  //     await loadConversations();

  //   } catch (error) {
  //     console.error("Streaming error:", error);
  //     removeTypingIndicator();
  //     showToast("Failed to send message", "error");
  //   }
  // }

  async function handleSend() {
    const text = userInput.value.trim();

    if (!text) return;

    // ── Auto-create a conversation if none is active (default page state) ──
    if (!state.activeConversationId) {
      try {
        // Derive a short title from the first message (max 40 chars)
        const autoTitle = text.length > 40 ? text.slice(0, 37).trimEnd() + "…" : text;
        const data = await createConversation(autoTitle);
        state.activeConversationId = data?.id || data?.data?.id;

        await loadConversations();
        console.log("Sending message to:", state.activeConversationId);
        // Highlight the newly created conversation in the sidebar
        const newConvElement = Array.from(chatListDiv.children).find(
          (el) => el.querySelector && el.querySelector("p")?.textContent === autoTitle
        );
        if (newConvElement) {
          chatListDiv.querySelectorAll(".chat-item").forEach((c) => {
            c.classList.remove("bg-blue-100", "border-blue-400", "bg-blue-50", "border-blue-200");
            c.classList.add("border-transparent");
          });
          newConvElement.classList.add("bg-blue-100", "border-blue-400");
          newConvElement.classList.remove("border-transparent");
        }

        showToast("New conversation started", "success");
      } catch (err) {
        console.error("Auto-create conversation failed:", err);
        showToast("Could not start a conversation. Please try again.", "error");
        return;
      }
    }

    const wantsFileGeneration = generateFileCheckbox?.checked === true;

    //RENDER USER MESSAGE IMMEDIATELY
    addUserMessage(text);
    userInput.value = "";

    // SAVE USER MESSAGE (DB)
    let userMessage;
    try {
      userMessage = await sendMessage(state.activeConversationId, text);
    } catch (err) {
      console.error(err);
      showToast("Failed to send message", "error");
      return;
    }

    const parentMessageId =
      userMessage?.data?.id ||
      userMessage?.id ||
      userMessage?.data?.message_id;

      console.log("Parent Message ID:", parentMessageId)
    if (!parentMessageId) {
      showToast("Message sync failed", "error");
      return;
    }

    // UPLOAD FILES (IF ANY) — LINK TO USER MESSAGE
    const filesWereUploaded = selectedFiles.length > 0;

    if (filesWereUploaded) {
      try {
        await uploadConversationFiles(
          state.activeConversationId,
          selectedFiles,
          parentMessageId
        );
        selectedFiles = [];
        renderFilePreview();
      } catch (err) {
        console.error(err);
        showToast("File upload failed", "error");
        return;
      }
    }

    // FILE GENERATION FLOW (NO STREAMING)
    if (wantsFileGeneration) {
      generateFileCheckbox.checked = false;
      addTypingIndicator();

      try {
        await generateFile(
          state.activeConversationId,
          text,
          parentMessageId
        );

        // Backend creates assistant message + file
        removeTypingIndicator();

        // Reload messages + files for persistence
        await openConversation(
          state.activeConversationId,
          document.querySelector(".chat-item.bg-blue-100")
        );

        return;
      } catch (err) {
        console.error(err);
        removeTypingIndicator();
        showToast("File generation failed", "error");
        return;
      }
    }

    // NORMAL CHAT FLOW (STREAMING)
    addTypingIndicator();

    const aiMessageDiv = addAIMessage("");
    const aiParagraph = aiMessageDiv.querySelector(".ai-response");
    let aiTextSoFar = "";

    try {
      /* ---------- OPTIONAL: WAIT UNTIL FILES READY ---------- */
      if (filesWereUploaded) {
        // await waitForFilesToLink(state.activeConversationId, parentMessageId);
        try {
          await waitUntilFilesReady(state.activeConversationId);
        } catch {
          console.warn("Files not fully indexed yet, continuing");
        }
      }

      /* ---------- OPTIONAL: RETRIEVAL ---------- */
      let finalPrompt = text;

      try {
        const chunks = await retrieveChunks(
          state.activeConversationId,
          text
        );

        if (Array.isArray(chunks) && chunks.length > 0) {
          const context = chunks
            .slice(0, 2)
            .map((c, i) => `[Context ${i + 1}]\n${c.text}`)
            .join("\n\n");

          finalPrompt = `
            You are an AI assistant.
            Answer ONLY using the context below.
            If the answer is not present, say you do not know.

            Context:
            ${context}

            Question:
            ${text}
          `.trim();
        }
      } catch (err) {
        console.warn("Retrieval failed, using raw prompt");
      }

      /* ---------- STREAM ASSISTANT RESPONSE ---------- */
      const reader = await streamAssistant(
        state.activeConversationId,
        finalPrompt,
        parentMessageId
      );

      const decoder = new TextDecoder("utf-8");
      let buffer = "";

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const parts = buffer.split("\n\n");
        buffer = parts.pop();

        for (const part of parts) {
          if (!part.startsWith("data: ")) continue;

          const json = JSON.parse(part.replace("data: ", ""));

          if (json.type === "token") {
            aiTextSoFar += json.value;
            aiParagraph.innerHTML = renderMarkdown(aiTextSoFar);
            enhanceCodeBlocks(aiMessageDiv);
            scrollBottom();
          }

          if (json.type === "done") {
            removeTypingIndicator();
          }
        }
      }

      removeTypingIndicator();

      /* ---------- RELOAD FOR FILE ATTACHMENTS ---------- */
      await openConversation(
        state.activeConversationId,
        document.querySelector(".chat-item.bg-blue-100")
      );

    } catch (err) {
      console.error("Streaming error:", err);
      removeTypingIndicator();
      showToast("Failed to get AI response", "error");
    }
  }


  // async function handleSend() {
  //   const text = userInput.value.trim();
  //   if (!text || !state.activeConversationId) {
  //     showToast("Please select or create a conversation first", "warning");
  //     return;
  //   }

  //   /* 1️⃣ Render user message */
  //   addUserMessage(text);
  //   userInput.value = "";

  //   /* 2️⃣ AI placeholder + loader */
  //   addTypingIndicator();
  //   let typingStopped = false;
  //   const stopTyping = () => {
  //     if (!typingStopped) {
  //       removeTypingIndicator();
  //       typingStopped = true;
  //     }
  //   };

  //   const aiMessageDiv = addAIMessage("");
  //   const aiParagraph = aiMessageDiv.querySelector(".ai-response");
  //   let aiTextSoFar = "";

  //   try {
  //     /* 3️⃣ Upload files (if any) */
  //     const filesWereUploaded = selectedFiles.length > 0;

  //     if (filesWereUploaded) {
  //       await uploadConversationFiles(
  //         state.activeConversationId,
  //         selectedFiles
  //       );
  //       selectedFiles = [];
  //       renderFilePreview();
  //     }

  //     /* 4️⃣ Save user message */
  //     const userMessage = await sendMessage(
  //       state.activeConversationId,
  //       text
  //     );

  //     const parentMessageId =
  //       userMessage?.data?.id ||
  //       userMessage?.id ||
  //       userMessage?.data?.message_id;

  //     if (!parentMessageId) {
  //       throw new Error("parentMessageId missing");
  //     }

  //     /* 5️⃣ ⏳ WAIT UNTIL FILES ARE READY (KEY FIX) */
  //     if (filesWereUploaded) {
  //       const ready = await waitUntilFilesReady(
  //         state.activeConversationId
  //       );

  //       if (!ready) {
  //         console.warn("Files not indexed in time, continuing anyway");
  //       }
  //     }

  //     /* 6️⃣ Retrieval (now deterministic) */
  //     let finalPrompt = text;

  //     const chunks = await retrieveChunks(
  //       state.activeConversationId,
  //       text
  //     );

  //     if (Array.isArray(chunks) && chunks.length > 0) {
  //       const context = chunks
  //         .slice(0, 2)
  //         .map((c, i) => `[Context ${i + 1}]\n${c.text}`)
  //         .join("\n\n");

  //       finalPrompt = `
  // You are an AI assistant.
  // Answer ONLY using the context below.
  // If the answer is not present, say you do not know.

  // Context:
  // ${context}

  // Question:
  // ${text}
  //       `.trim();
  //     }

  //     /* 7️⃣ Stream AI response (POST-based) */
  //     const reader = await streamAssistant(
  //       state.activeConversationId,
  //       finalPrompt,
  //       parentMessageId
  //     );

  //     const decoder = new TextDecoder("utf-8");
  //     let buffer = "";

  //     while (true) {
  //       const { value, done } = await reader.read();
  //       if (done) break;

  //       buffer += decoder.decode(value, { stream: true });
  //       const parts = buffer.split("\n\n");
  //       buffer = parts.pop();

  //       for (const part of parts) {
  //         if (!part.startsWith("data: ")) continue;

  //         const json = JSON.parse(part.replace("data: ", ""));
  //         if (json.type === "token") {
  //           aiTextSoFar += json.value;
  //           aiParagraph.innerHTML = renderMarkdown(aiTextSoFar);
  //           enhanceCodeBlocks(aiMessageDiv);
  //           scrollBottom();
  //         }
  //         if (json.type === "done") {
  //           stopTyping();
  //         }
  //       }
  //     }

  //     stopTyping();
  //     await loadConversations();

  //   } catch (err) {
  //     console.error("❌ handleSend failed:", err);
  //     stopTyping();
  //     showToast("Failed to send message", "error");
  //   }
  // }


  /* ---------- NEW CHAT MODAL ---------- */
  function openNewChatModal() {
    const modal = document.getElementById("newChatModal");
    modal.classList.remove("hidden");
    document.getElementById("chatTitleInput").focus();
  }

  window.closeNewChatModal = function () {
    const modal = document.getElementById("newChatModal");
    modal.classList.add("hidden");
    modal.dataset.renameId = "";
    modal.querySelector("h3").textContent = "New Conversation";
    document.getElementById("chatTitleInput").value = "";
  };

  window.handleNewChatSubmit = async function (event) {
    event.preventDefault();
    const modal = document.getElementById("newChatModal");
    const title = document.getElementById("chatTitleInput").value.trim();
    if (!title) return;

    const renameId = modal.dataset.renameId;

    if (renameId) {
      // RENAME mode
      try {
        await updateConversationTitle(renameId, title); // assumes this API exists
        showToast("Conversation renamed", "success");
        closeNewChatModal();
        await loadConversations();
        // Re-highlight if it's the active one
        if (state.activeConversationId === renameId) {
          const el = document.querySelector(`#chatList .chat-item[data-id="${renameId}"]`) ||
            Array.from(document.querySelectorAll("#chatList .chat-item")).find(
              (el) => el.querySelector("p")?.textContent === title
            );
          if (el) {
            chatListDiv.querySelectorAll(".chat-item").forEach((c) => {
              c.classList.remove("bg-blue-100", "border-blue-400", "bg-blue-50", "border-blue-200");
              c.classList.add("border-transparent");
            });
            el.classList.add("bg-blue-100", "border-blue-400");
            el.classList.remove("border-transparent");
          }
        }
      } catch (err) {
        showToast("Failed to rename conversation", "error");
        console.error(err);
      }
      return;
    }

    // CREATE mode
    resetFileState();
    try {
      const data = await createConversation(title);
      state.activeConversationId = data.id;

      closeNewChatModal();
      clearMessages();
      await loadConversations();

      showToast("Conversation created successfully", "success");

      const newConvElement = Array.from(chatListDiv.querySelectorAll(".chat-item")).find(
        (el) => el.querySelector("p")?.textContent === title
      );
      if (newConvElement) {
        newConvElement.click();
      }
    } catch (error) {
      showToast("Failed to create conversation", "error");
      console.error("Error creating conversation:", error);
    }
  };

  // ---------- FILE STATE ----------
  let selectedFiles = [];

  const fileInput = document.getElementById("fileInput");
  const uploadBtn = document.getElementById("uploadBtn");
  const filePreviewContainer = document.getElementById("filePreviewContainer");
  const dropZone = document.getElementById("dropZone");

  function resetFileState() {
    selectedFiles = [];
    renderFilePreview();
  }

  uploadBtn.addEventListener("click", () => {
    fileInput.click();
  });

  fileInput.addEventListener("change", (e) => {
    handleFiles(Array.from(e.target.files));
    fileInput.value = ""; // reset
  });

  document.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropZone.classList.remove("hidden");
    dropZone.classList.add("flex");
  });

  document.addEventListener("dragleave", (e) => {
    if (e.target === document || e.clientY <= 0) {
      hideDropZone();
    }
  });

  document.addEventListener("drop", (e) => {
    e.preventDefault();
    hideDropZone();

    if (e.dataTransfer?.files?.length) {
      handleFiles(Array.from(e.dataTransfer.files));
    }
  });

  function hideDropZone() {
    dropZone.classList.add("hidden");
    dropZone.classList.remove("flex");
  }

  function renderFilePreview() {
    const container = filePreviewContainer.querySelector("div");
    container.innerHTML = "";

    if (!selectedFiles.length) {
      filePreviewContainer.classList.add("hidden");
      return;
    }

    filePreviewContainer.classList.remove("hidden");

    selectedFiles.forEach((file, index) => {
      const chip = document.createElement("div");
      chip.className =
        "flex items-center gap-2 bg-blue-100 text-blue-700 px-3 py-1 rounded-full text-sm shadow";

      chip.innerHTML = `
        <span class="truncate max-w-[120px]">${file.name}</span>
        <button
          class="text-blue-600 hover:text-red-600 font-bold"
          onclick="removeFile(${index})"
        >
          ×
        </button>
      `;

      container.appendChild(chip);
    });
  }
  function handleFiles(files) {
    if (!files || !files.length) return;

    const MAX_SIZE_MB = 10;

    files.forEach((file) => {
      if (file.size > MAX_SIZE_MB * 1024 * 1024) {
        showToast(`File too large: ${file.name}`, "warning");
        return;
      }

      selectedFiles.push(file);
    });

    renderFilePreview();
  }

  window.removeFile = function (index) {
    selectedFiles.splice(index, 1);
    renderFilePreview();
  };

});
