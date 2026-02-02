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
  const state = {
    activeConversationId: null,
    userId: localStorage.getItem("user_id"),
  };
  let conversationIdToDelete = null;

  const messagesDiv = document.getElementById("messages");
  const welcomeMessage = document.getElementById("welcomeMessage");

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
    if (event.key === "Enter") {
      event.preventDefault();
      handleSend();
    }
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

      data.data.forEach((conv) => {
        const div = document.createElement("div");
        div.className =
          "chat-item relative p-3 rounded-xl hover:bg-blue-50 cursor-pointer transition-all duration-200 group border border-transparent hover:border-blue-200";
        div.innerHTML = `
          <div class="pr-8">
            <p class="text-sm font-semibold text-gray-900 truncate">${escapeHtml(
              conv.title
            )}</p>
            <p class="text-xs text-gray-500 truncate mt-1">${
              conv.last_message ? escapeHtml(conv.last_message) : "No messages yet"
            }</p>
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
              <button onclick="deleteConversation('${conv.id}')" class="w-full text-left px-4 py-2 text-sm text-red-600 hover:bg-red-50 rounded-lg transition flex items-center gap-2">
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
        chatListDiv.appendChild(div);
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

      [...chatListDiv.children].forEach((c) => {
        c.classList.remove("bg-blue-50", "border-blue-200");
        c.classList.add("border-transparent");
      });
      el.classList.add("bg-blue-50", "border-blue-200");
      el.classList.remove("border-transparent");

      const messages = await getMessages(conversationId);

      messagesDiv.innerHTML = "";
      hideWelcomeMessage();

      if (!messages.data || messages.data.length === 0) {
        showWelcomeMessage();
        return;
      }

      messages.data.forEach((msg) => {
        msg.role === "user"
          ? addUserMessage(msg.content)
          : addAIMessage(msg.content);
      });
    } catch (error) {
      showToast("Failed to load messages", "error");
      console.error("Error opening conversation:", error);
    }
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
  async function handleSend() {
    const text = userInput.value.trim();

    if (!text || !state.activeConversationId) {
      if (!state.activeConversationId) {
        showToast("Please select or create a conversation first", "warning");
      }
      return;
    }

    // 1️⃣ Show user message instantly
    addUserMessage(text);
    userInput.value = "";

    // 2️⃣ Add empty AI message + loader
    addTypingIndicator();
    const aiMessageDiv = addAIMessage("");
    const aiParagraph = aiMessageDiv.querySelector(".ai-response");
    let aiTextSoFar = "";
    // 📎 Upload files first (if any)
    let filesWereUploaded = false;
    if (selectedFiles.length) {
      await uploadConversationFiles(
        state.activeConversationId,
        selectedFiles
      );
      selectedFiles = [];
      renderFilePreview();
      filesWereUploaded = true;
    }

    try {
      // 3️⃣ Save user message (DB) — KEEP ORIGINAL TEXT
      const userMessage = await sendMessage(state.activeConversationId, text);

      // 🔥 4️⃣ FRONTEND RETRIEVAL (ONLY IF FILES EXIST)
      let finalPrompt = text;

      if (filesWereUploaded) {
        try {
          const chunks = await retrieveChunks(
            state.activeConversationId,
            text
          );
          // 🔍 DEBUG LOGS — START
          console.log("📦 Retrieved chunks raw:", chunks);

          if (chunks && chunks.length > 0) {
            console.log(`✅ Retrieved ${chunks.length} chunks`);
            chunks.forEach((chunk, index) => {
              console.log(
                `🧩 Chunk ${index + 1}:`,
                chunk.text?.slice(0, 200) // preview first 200 chars
              );
            });
          } else {
            console.log("❌ No chunks retrieved");
          }
          // 🔍 DEBUG LOGS — END

          if (chunks && chunks.length > 0) {
            const topChunks = chunks.slice(0, 2);
            const context = topChunks
              .map((chunk, i) => `[Context ${i + 1}]\n${chunk.text}`)
              .join("\n\n");

            finalPrompt = `
              You are an AI assistant.
              Answer ONLY using the context below.
              If the answer is not present, say you do not know.

              Context:
              ${context}

              Question:
              ${text}`.trim();

            console.log("📚 Context injected from retrieved chunks");
          } else {
            console.log("ℹ️ No relevant chunks found");
          }
        } catch (err) {
          console.warn("Retrieval failed, falling back to normal prompt", err);
        }
      }
      console.log("🧠 FINAL PROMPT SENT TO AI:\n", finalPrompt);

      // 5️⃣ Start streaming fetch (UNCHANGED LOGIC)
      const response = await streamAssistant(
        state.activeConversationId,
        finalPrompt,
        userMessage.data.id
      );

      if (!response.ok) {
        removeTypingIndicator();
        addAIMessage("Failed to get AI response");
        return;
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");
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
              aiTextSoFar += json.value;
              aiParagraph.innerHTML = renderMarkdown(aiTextSoFar);
              enhanceCodeBlocks(aiMessageDiv);
              scrollBottom();
            }else if (json.type === "done") {
                removeTypingIndicator(); // stop loader
            }
          }
        }
      }
      // removeTypingIndicator();
      await loadConversations();

    } catch (error) {
      console.error("Streaming error:", error);
      removeTypingIndicator();
      showToast("Failed to send message", "error");
    }
  }


  /* ---------- NEW CHAT MODAL ---------- */
  function openNewChatModal() {
    const modal = document.getElementById("newChatModal");
    modal.classList.remove("hidden");
    document.getElementById("chatTitleInput").focus();
  }

  window.closeNewChatModal = function () {
    const modal = document.getElementById("newChatModal");
    modal.classList.add("hidden");
    document.getElementById("chatTitleInput").value = "";
  };

  window.handleNewChatSubmit = async function (event) {
    event.preventDefault();
    resetFileState();
    const title = document.getElementById("chatTitleInput").value.trim();

    if (!title) return;

    try {
      const data = await createConversation(title);
      state.activeConversationId = data.id;

      closeNewChatModal();
      clearMessages();
      await loadConversations();

      showToast("Conversation created successfully", "success");

      // Auto-select the new conversation
      const newConvElement = Array.from(chatListDiv.children).find(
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
  // ===================================================================================================================================================
  // ===================================================================================================================================================
  // ===================================================================================================================================================
  // ===================================================================================================================================================
  // ===================================================================================================================================================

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
