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
    selectedAgent: null,
    knownAgents: new Set(),
    mention: {
      active: false,
      loading: false,
      query: "",
      start: -1,
      end: -1,
      suggestions: [],
      selectedIndex: 0,
    },
  };
  let isSending = false;
  let conversationIdToDelete = null;

  const messagesDiv = document.getElementById("messages");
  const welcomeMessage = document.getElementById("welcomeMessage");
  const generateFileCheckbox = document.getElementById("generateFileCheckbox");
  let agentMentionDropdown = document.getElementById("agentMentionDropdown");
  const agentChipContainer = document.getElementById("agentChipContainer");
  const selectedAgentText = document.getElementById("selectedAgentText");
  const clearAgentBtn = document.getElementById("clearAgentBtn");
  const agentSelectBtn = document.getElementById("agentSelectBtn");
  const agentSelectLabel = document.getElementById("agentSelectLabel");
  const agentSelectMenu = document.getElementById("agentSelectMenu");
  const MENTION_DEBUG = true;
  const AGENT_STATUS_CACHE_KEY = "agent_status_cache_v1";

  function mentionLog(...args) {
    if (!MENTION_DEBUG) return;
    console.log("[mention]", ...args);
  }

  function ensureMentionDropdown() {
    if (!agentMentionDropdown) {
      const created = document.createElement("div");
      created.id = "agentMentionDropdown";
      created.className = "mention-dropdown hidden rounded-xl border border-blue-100 bg-white shadow-xl";
      agentMentionDropdown = created;
      mentionLog("Overlay element recreated");
    }
    // Force body-level portal to avoid clipping/stacking issues from composer containers.
    if (agentMentionDropdown.parentElement !== document.body) {
      document.body.appendChild(agentMentionDropdown);
      mentionLog("Overlay moved to body");
    }
    return agentMentionDropdown;
  }

  function loadAgentStatusCache() {
    try {
      return JSON.parse(localStorage.getItem(AGENT_STATUS_CACHE_KEY) || "{}");
    } catch (_) {
      return {};
    }
  }

  function saveAgentStatusCache(cache) {
    localStorage.setItem(AGENT_STATUS_CACHE_KEY, JSON.stringify(cache));
  }

  function buildAgentStatusCacheKey(conversationId, parentMessageId) {
    return `${conversationId || "unknown"}:${parentMessageId || "unknown"}`;
  }

  function storeAgentStatus(conversationId, parentMessageId, statusPayload) {
    if (!conversationId || !parentMessageId || !statusPayload) return;
    const cache = loadAgentStatusCache();
    cache[buildAgentStatusCacheKey(conversationId, parentMessageId)] = statusPayload;
    saveAgentStatusCache(cache);
  }

  function readAgentStatus(conversationId, parentMessageId) {
    if (!conversationId || !parentMessageId) return null;
    const cache = loadAgentStatusCache();
    return cache[buildAgentStatusCacheKey(conversationId, parentMessageId)] || null;
  }



  function renderMarkdown(text) {
    const html = marked.parse(text || "");
    return DOMPurify.sanitize(html);
  }

  function debounce(fn, wait = 300) {
    let timer = null;
    return (...args) => {
      clearTimeout(timer);
      timer = setTimeout(() => fn(...args), wait);
    };
  }

  function formatAgentLabel(agentName) {
    if (!agentName) return "AI Agent";
    return agentName
      .replace(/_/g, " ")
      .replace(/\b\w/g, (char) => char.toUpperCase());
  }

  function stripMentions(text) {
    const withoutMentions = (text || "").replace(/(^|\s)@[A-Za-z0-9_]+/g, " ");
    return withoutMentions.replace(/\s{2,}/g, " ").trim();
  }

  function resolveAgentFromText(text) {
    const regex = /(^|\s)@([A-Za-z0-9_]+)/g;
    let match;
    let lastToken = "";
    while ((match = regex.exec(text || "")) !== null) {
      lastToken = match[2] || "";
    }
    if (!lastToken) return null;

    const normalized = lastToken.toLowerCase().replace(/[_\s-]/g, "");
    const knownAgents = Array.from(state.knownAgents);
    for (const agent of knownAgents) {
      const raw = agent.toLowerCase().replace(/[_\s-]/g, "");
      const label = formatAgentLabel(agent).toLowerCase().replace(/[_\s-]/g, "");
      if (raw === normalized || label === normalized || raw.startsWith(normalized) || label.startsWith(normalized)) {
        return agent;
      }
    }
    return null;
  }

  function getStatusDisplay(status = "processing") {
    const normalized = (status || "processing").toLowerCase();
    if (normalized === "completed") {
      return { text: "Completed", className: "agent-status-completed" };
    }
    if (normalized === "failed") {
      return { text: "Failed", className: "agent-status-failed" };
    }
    return { text: "Thinking...", className: "agent-status-processing" };
  }

  function parseMentionContext(value, cursorPosition) {
    const beforeCursor = value.slice(0, cursorPosition);
    const atIndex = beforeCursor.lastIndexOf("@");

    if (atIndex < 0) {
      return null;
    }

    const charBefore = atIndex > 0 ? beforeCursor[atIndex - 1] : " ";
    if (charBefore && !/\s/.test(charBefore)) {
      return null;
    }

    const mentionCandidate = beforeCursor.slice(atIndex + 1);
    if (/\s/.test(mentionCandidate)) {
      return null;
    }

    return {
      query: mentionCandidate,
      start: atIndex,
      end: cursorPosition,
    };
  }

  function closeMentionDropdown() {
    ensureMentionDropdown();
    state.mention.active = false;
    state.mention.loading = false;
    state.mention.query = "";
    state.mention.start = -1;
    state.mention.end = -1;
    state.mention.suggestions = [];
    state.mention.selectedIndex = 0;
    agentMentionDropdown.classList.add("hidden");
    agentMentionDropdown.innerHTML = "";
  }

  function closeAgentSelectMenu() {
    agentSelectMenu.classList.add("hidden");
  }

  function renderAgentSelectMenu() {
    const agents = Array.from(state.knownAgents).sort((a, b) =>
      formatAgentLabel(a).localeCompare(formatAgentLabel(b))
    );
    const rows = [
      `
      <button type="button" data-agent="" class="agent-select-item w-full text-left px-3 py-2 text-xs ${!state.selectedAgent ? "bg-blue-50 text-blue-700 font-semibold" : "text-gray-700 hover:bg-blue-50"}">
        Auto Select
      </button>
      `,
      ...agents.map((agent) => `
        <button type="button" data-agent="${escapeHtml(agent)}" class="agent-select-item w-full text-left px-3 py-2 text-xs ${state.selectedAgent === agent ? "bg-blue-50 text-blue-700 font-semibold" : "text-gray-700"}">
          ${escapeHtml(formatAgentLabel(agent))}
        </button>
      `),
    ];
    agentSelectMenu.innerHTML = rows.join("");
  }

  function setSelectedAgent(agentName) {
    state.selectedAgent = agentName || null;
    agentSelectLabel.textContent = state.selectedAgent
      ? `Agent: ${formatAgentLabel(state.selectedAgent)}`
      : "Agent: Auto";

    if (!state.selectedAgent) {
      agentChipContainer.classList.add("hidden");
      selectedAgentText.textContent = "";
      renderAgentSelectMenu();
      return;
    }
    selectedAgentText.textContent = `Using: ${formatAgentLabel(state.selectedAgent)}`;
    agentChipContainer.classList.remove("hidden");
    state.knownAgents.add(state.selectedAgent);
    renderAgentSelectMenu();
  }

  function selectMentionSuggestion(agentName) {
    const raw = userInput.value;
    const start = state.mention.start;
    const end = state.mention.end;
    if (start < 0 || end < 0) return;

    const merged = `${raw.slice(0, start)} ${raw.slice(end)}`;
    userInput.value = merged.replace(/\s{2,}/g, " ").trimStart();
    userInput.focus();
    const cursor = Math.max(0, start);
    userInput.setSelectionRange(cursor, cursor);

    setSelectedAgent(agentName);
    closeMentionDropdown();
    userInput.dispatchEvent(new Event("input"));
  }

  function renderMentionDropdown() {
    ensureMentionDropdown();
    const rect = userInput.getBoundingClientRect();
    const viewportWidth = window.innerWidth || document.documentElement.clientWidth;
    const viewportHeight = window.innerHeight || document.documentElement.clientHeight;
    const desiredWidth = 200;
    const desiredHeight = 180;
    const left = Math.min(
      rect.left,
      Math.max(8, viewportWidth - desiredWidth - 8)
    );
    // Keep overlay visible within viewport: prefer below, then above, then clamp.
    let top = rect.bottom + 6;
    if (top + desiredHeight > viewportHeight - 8) {
      top = rect.top - desiredHeight - 6;
    }
    top = Math.max(8, Math.min(top, viewportHeight - desiredHeight - 8));
    agentMentionDropdown.style.left = `${Math.max(8, left)}px`;
    agentMentionDropdown.style.top = `${top}px`;
    agentMentionDropdown.style.width = `${desiredWidth}px`;
    agentMentionDropdown.style.zIndex = "9999";
    mentionLog("Render overlay", {
      query: state.mention.query,
      loading: state.mention.loading,
      suggestionsCount: state.mention.suggestions.length,
      left: agentMentionDropdown.style.left,
      top: agentMentionDropdown.style.top,
    });

    const suggestions = state.mention.suggestions.slice(0, 6);
    if (state.mention.loading && !suggestions.length) {
      agentMentionDropdown.innerHTML = `
        <div class="px-3 py-2 text-xs text-gray-500">Loading agents...</div>
      `;
      agentMentionDropdown.classList.remove("hidden");
      agentMentionDropdown.style.display = "block";
      return;
    }

    if (!suggestions.length) {
      agentMentionDropdown.innerHTML = `
        <div class="px-3 py-2 text-xs text-gray-500">No agents found</div>
      `;
      agentMentionDropdown.classList.remove("hidden");
      agentMentionDropdown.style.display = "block";
      return;
    }

    agentMentionDropdown.innerHTML = suggestions
      .map((agent, index) => {
        const label = formatAgentLabel(agent);
        const query = (state.mention.query || "").trim();
        let highlightedLabel = escapeHtml(label);
        if (query) {
          const escapedQuery = query.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
          highlightedLabel = escapeHtml(label).replace(
            new RegExp(`(${escapedQuery})`, "ig"),
            "<mark class=\"bg-blue-100 text-blue-700 rounded px-0.5\">$1</mark>"
          );
        }
        const isActive = index === state.mention.selectedIndex;
        return `
          <button
            type="button"
            data-agent="${escapeHtml(agent)}"
            class="agent-suggestion-item w-full text-left px-3 py-2 text-sm ${isActive ? "bg-blue-50 text-blue-700" : "text-gray-700"}"
          >
            <span class="font-semibold">${highlightedLabel}</span>
          </button>
        `;
      })
      .join("");

    agentMentionDropdown.classList.remove("hidden");
    agentMentionDropdown.style.display = "block";
  }

  function collectSuggestionsFromPayload(payload) {
    const fromSuggestions = payload?.agent_suggestions;
    const fromData = payload?.data?.agent_suggestions || payload?.data?.metadata?.mention_suggestions;
    const suggestions = Array.isArray(fromSuggestions)
      ? fromSuggestions
      : Array.isArray(fromData)
        ? fromData
        : [];
    suggestions.forEach((agent) => state.knownAgents.add(agent));
    renderAgentSelectMenu();
  }

  const fetchMentionSuggestionsDebounced = debounce(async (query) => {
    try {
      mentionLog("Fetching API suggestions", { query });
      const suggestions = await getAgentSuggestions(query, 6);
      state.mention.loading = false;
      mentionLog("API suggestions received", suggestions);
      if (Array.isArray(suggestions) && suggestions.length) {
        state.mention.suggestions = suggestions.slice(0, 6);
      } else {
        const localAgents = Array.from(state.knownAgents);
        const q = (query || "").toLowerCase();
        state.mention.suggestions = localAgents
          .filter((agent) => !q || agent.toLowerCase().includes(q))
          .slice(0, 6);
      }
      state.mention.selectedIndex = 0;
      renderMentionDropdown();
    } catch (_) {
      state.mention.loading = false;
      mentionLog("API suggestion fetch failed, falling back to local");
      const localAgents = Array.from(state.knownAgents);
      const q = (query || "").toLowerCase();
      state.mention.suggestions = localAgents
        .filter((agent) => !q || agent.toLowerCase().includes(q))
        .slice(0, 6);
      renderMentionDropdown();
    }
  }, 300);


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

  function addAIMessage(text = "", metadata = {}) {
    hideWelcomeMessage();
    const activeAgent = metadata.activeAgent || metadata.active_agent;
    const statusInfo = getStatusDisplay(metadata.status || "completed");
    const steps = Array.isArray(metadata.steps) ? metadata.steps : [];
    const div = document.createElement("div");
    div.className = "max-w-3xl fade-in";
    div.innerHTML = `
    <div class="flex gap-3">
      <div class="w-10 h-10 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full flex items-center justify-center text-white font-bold shadow-md flex-shrink-0">
        AI
      </div>
      <div class="bg-white/80 backdrop-blur-sm p-4 rounded-2xl shadow-lg border border-blue-100 max-w-[min(72vw,56rem)] overflow-hidden">
        <div class="mb-2 flex flex-wrap items-center gap-2">
          <span class="inline-flex items-center rounded-full border border-blue-200 bg-blue-50 px-2.5 py-1 text-[11px] font-semibold text-blue-700">${escapeHtml(formatAgentLabel(activeAgent))}</span>
          <span class="agent-status-pill ${statusInfo.className}">${statusInfo.text}</span>
        </div>
        <div class="prose prose-sm max-w-none ai-response" style="overflow-wrap:anywhere;word-break:break-word;">
          ${renderMarkdown(text)}
        </div>
        ${steps.length ? `
          <details class="mt-2 text-xs text-gray-600">
            <summary class="cursor-pointer select-none">Execution Steps</summary>
            <ul class="mt-1 space-y-1">
              ${steps.map((step) => `<li>• ${escapeHtml(step)}</li>`).join("")}
            </ul>
          </details>
        ` : ""}
      </div>
    </div>
  `;
    messagesDiv.appendChild(div);
    enhanceCodeBlocks(div);
    scrollBottom();
    return div;
  }

  function addTypingIndicator(agentName = null) {
    hideWelcomeMessage();
    const label = formatAgentLabel(agentName || state.selectedAgent);
    const div = document.createElement("div");
    div.className = "max-w-3xl fade-in";
    div.id = "typingIndicator";
    div.innerHTML = `
    <div class="flex gap-3">
      <div class="w-10 h-10 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full flex items-center justify-center text-white font-bold shadow-md flex-shrink-0">
        AI
      </div>
      <div class="bg-white/80 backdrop-blur-sm p-4 rounded-2xl shadow-lg border border-blue-100">
        <div class="mb-2">
          <span class="inline-flex items-center rounded-full border border-blue-200 bg-blue-50 px-2.5 py-1 text-[11px] font-semibold text-blue-700">${escapeHtml(label)}</span>
        </div>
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
      pre.style.maxWidth = "100%";
      pre.style.overflowX = "auto";
      pre.style.whiteSpace = "pre";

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
    card.dataset.fileId = file.id;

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
          <p class="file-status-label" style="margin:2px 0 0;font-size:11px;color:#818cf8;">
            ${file.extension.toUpperCase()} &bull; ${file.status}
          </p>
        </div>
      </div>

      <div style="position:relative;flex-shrink:0;margin-left:4px;">
        <button
          type="button"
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
            type="button"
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
            type="button"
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

  function updateFileCardStatus(fileId, status) {
    const label = document.querySelector(`[data-file-id="${fileId}"] .file-status-label`);
    if (label) {
      const extension = label.textContent.split("•")[0]?.trim() || "";
      label.innerHTML = `${extension} &bull; ${status}`;
    }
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

  const chatListDiv = document.getElementById("chatList");
  const userInput = document.getElementById("userInput");
  const sendBtn = document.getElementById("sendBtn");
  const newChatBtn = document.getElementById("newChatBtn");

  /* ---------- INIT ---------- */
  ensureMentionDropdown();
  loadConversations();
  renderAgentSelectMenu();
  getAgentSuggestions("", 6)
    .then((agents) => {
      if (Array.isArray(agents)) {
        agents.forEach((agent) => state.knownAgents.add(agent));
        renderAgentSelectMenu();
      }
    })
    .catch(() => {});

  /* ---------- EVENT BINDINGS ---------- */
  sendBtn.addEventListener("click", (event) => handleSend(event));
  newChatBtn.addEventListener("click", openNewChatModal);

  userInput.addEventListener("keydown", function (event) {
    if (state.mention.active && state.mention.suggestions.length) {
      if (event.key === "ArrowDown") {
        event.preventDefault();
        state.mention.selectedIndex =
          (state.mention.selectedIndex + 1) % state.mention.suggestions.length;
        renderMentionDropdown();
        return;
      }
      if (event.key === "ArrowUp") {
        event.preventDefault();
        state.mention.selectedIndex =
          (state.mention.selectedIndex - 1 + state.mention.suggestions.length) % state.mention.suggestions.length;
        renderMentionDropdown();
        return;
      }
      if (event.key === "Enter" || event.key === "Tab") {
        event.preventDefault();
        const selected = state.mention.suggestions[state.mention.selectedIndex];
        if (selected) {
          selectMentionSuggestion(selected);
        }
        return;
      }
    }

    if (event.key === "Escape" && state.mention.active) {
      closeMentionDropdown();
      return;
    }

    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSend(event);
    }
  });

  // Character counter
  const charCounter = document.getElementById("charCounter");
  const MAX_CHARS = 4000;
  function updateSendButtonState() {
    sendBtn.disabled = isSending || !userInput.value.trim();
    sendBtn.classList.toggle("opacity-60", sendBtn.disabled);
    sendBtn.classList.toggle("cursor-not-allowed", sendBtn.disabled);
  }
  userInput.addEventListener("input", function () {
    const len = userInput.value.length;
    charCounter.textContent = `${len} / ${MAX_CHARS}`;
    charCounter.classList.toggle("text-red-500", len > MAX_CHARS * 0.9);
    charCounter.classList.toggle("text-gray-400", len <= MAX_CHARS * 0.9);

    updateSendButtonState();

    const cursorPosition = userInput.selectionStart ?? userInput.value.length;
    const mentionContext = parseMentionContext(userInput.value, cursorPosition);
    if (!mentionContext) {
      mentionLog("No mention context", { value: userInput.value, cursorPosition });
      closeMentionDropdown();
      return;
    }

    state.mention.active = true;
    state.mention.loading = true;
    state.mention.query = mentionContext.query;
    state.mention.start = mentionContext.start;
    state.mention.end = mentionContext.end;
    const q = (mentionContext.query || "").toLowerCase();
    state.mention.suggestions = Array.from(state.knownAgents)
      .filter((agent) => !q || agent.toLowerCase().includes(q))
      .slice(0, 6);
    state.mention.selectedIndex = 0;
    mentionLog("Mention detected", {
      query: mentionContext.query,
      localSuggestions: state.mention.suggestions,
      knownAgents: Array.from(state.knownAgents),
    });
    renderMentionDropdown();
    fetchMentionSuggestionsDebounced(mentionContext.query);
  });
  updateSendButtonState();

  clearAgentBtn.addEventListener("click", () => {
    setSelectedAgent(null);
    userInput.focus();
  });

  agentSelectBtn.addEventListener("click", (event) => {
    event.stopPropagation();
    renderAgentSelectMenu();
    agentSelectMenu.classList.toggle("hidden");
  });

  agentSelectMenu.addEventListener("mousedown", (event) => {
    const button = event.target.closest(".agent-select-item");
    if (!button) return;
    event.preventDefault();
    const agent = button.dataset.agent || null;
    setSelectedAgent(agent);
    closeAgentSelectMenu();
    userInput.focus();
  });

  agentMentionDropdown.addEventListener("mousedown", (event) => {
    const button = event.target.closest(".agent-suggestion-item");
    if (!button) return;
    event.preventDefault();
    const agent = button.dataset.agent;
    if (agent) {
      selectMentionSuggestion(agent);
    }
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
    if (!event.target.closest("#agentMentionDropdown") && event.target !== userInput) {
      closeMentionDropdown();
    }
    if (!event.target.closest("#agentSelectBtn") && !event.target.closest("#agentSelectMenu")) {
      closeAgentSelectMenu();
    }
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
          messageDiv = addUserMessage(stripMentions(msg.content) || msg.content);
          const relatedFiles = filesByParent.get(msg.id) || [];
          renderFilesAboveMessage(messageDiv, relatedFiles);
        } else {
          const statusMeta = msg.agent_status || msg.metadata?.agent_status || {};
          const cachedStatus = readAgentStatus(conversationId, msg.parent_message_id);
          const effectiveStatus = statusMeta.active_agent ? statusMeta : (cachedStatus || statusMeta);
          if (statusMeta.active_agent) {
            state.knownAgents.add(statusMeta.active_agent);
          }
          if (cachedStatus?.active_agent) {
            state.knownAgents.add(cachedStatus.active_agent);
          }
          messageDiv = addAIMessage(msg.content, {
            activeAgent: effectiveStatus.active_agent || msg.active_agent,
            status: effectiveStatus.status || "completed",
            steps: effectiveStatus.steps,
          });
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

  async function handleSend(event) {
    event?.preventDefault?.();

    if (isSending) {
      return;
    }

    const rawText = userInput.value.trim();
    const selectedAgentForMessage = state.selectedAgent || resolveAgentFromText(rawText);
    const text = stripMentions(rawText) || rawText;

    if (!text) return;
    isSending = true;
    updateSendButtonState();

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
        isSending = false;
        updateSendButtonState();
        return;
      }
    }

    const wantsFileGeneration = generateFileCheckbox?.checked === true;

    //RENDER USER MESSAGE IMMEDIATELY
    const userMessageDiv = addUserMessage(text);
    userInput.value = "";
    closeMentionDropdown();

    // SAVE USER MESSAGE (DB)
    let userMessage;
    try {
      userMessage = await sendMessage(state.activeConversationId, text);
    } catch (err) {
      console.error(err);
      showToast("Failed to send message", "error");
      isSending = false;
      updateSendButtonState();
      return;
    }

    const parentMessageId =
      userMessage?.data?.id ||
      userMessage?.id ||
      userMessage?.data?.message_id;

      console.log("Parent Message ID:", parentMessageId)
    if (!parentMessageId) {
      showToast("Message sync failed", "error");
      isSending = false;
      updateSendButtonState();
      return;
    }

    // UPLOAD FILES (IF ANY) — LINK TO USER MESSAGE
    const filesWereUploaded = selectedFiles.length > 0;
    let uploadedFiles = [];

    if (filesWereUploaded) {
      try {
        uploadedFiles = await uploadConversationFiles(
          state.activeConversationId,
          selectedFiles,
          parentMessageId
        );
        renderFilesAboveMessage(userMessageDiv, uploadedFiles);
        selectedFiles = [];
        renderFilePreview();
      } catch (err) {
        console.error(err);
        showToast("File upload failed", "error");
        isSending = false;
        updateSendButtonState();
        return;
      }
    }

    // FILE GENERATION FLOW (NO STREAMING)
    if (wantsFileGeneration) {
      generateFileCheckbox.checked = false;
      addTypingIndicator(selectedAgentForMessage);

      try {
        await generateFile(
          state.activeConversationId,
          text,
          parentMessageId
        );

        // Backend creates assistant message + file
        removeTypingIndicator();
        storeAgentStatus(state.activeConversationId, parentMessageId, {
          active_agent: selectedAgentForMessage || null,
          status: "completed",
          steps: ["agent_selected", "response_generated"],
        });

        // Reload messages + files for persistence
        await openConversation(
          state.activeConversationId,
          document.querySelector(".chat-item.bg-blue-100")
        );

        setSelectedAgent(null);
        isSending = false;
        updateSendButtonState();
        return;
      } catch (err) {
        console.error(err);
        removeTypingIndicator();
        showToast("File generation failed", "error");
        setSelectedAgent(null);
        isSending = false;
        updateSendButtonState();
        return;
      }
    }

    // NORMAL CHAT FLOW (STREAMING)
    const aiMessageDiv = addAIMessage("", {
      activeAgent: selectedAgentForMessage || "general_assistant",
      status: "processing",
      steps: ["agent_selected"],
    });
    const aiParagraph = aiMessageDiv.querySelector(".ai-response");
    const aiStatusPill = aiMessageDiv.querySelector(".agent-status-pill");
    const aiAgentBadge = aiMessageDiv.querySelector(".border-blue-200.bg-blue-50");
    let aiTextSoFar = "";

    try {
      /* ---------- OPTIONAL: WAIT UNTIL FILES READY ---------- */
      if (filesWereUploaded) {
        try {
          const statuses = await waitUntilFilesReady(
            uploadedFiles.map((file) => file.id)
          );
          if (!statuses) {
            showToast("Files are still processing, answering without file context", "warning");
          } else {
            statuses.forEach((item) => updateFileCardStatus(item.file_id, item.status));
          }
        } catch {
          console.warn("Files failed to process, continuing without retrieval");
          showToast("One or more files failed to process", "warning");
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
        parentMessageId,
        selectedAgentForMessage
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

          if (json.active_agent || json.status || json.steps) {
            const statusInfo = getStatusDisplay(json.status || "processing");
            if (aiStatusPill) {
              aiStatusPill.className = `agent-status-pill ${statusInfo.className}`;
              aiStatusPill.textContent = statusInfo.text;
            }
            if (aiAgentBadge && json.active_agent) {
              aiAgentBadge.textContent = formatAgentLabel(json.active_agent);
            }
            if (json.active_agent) {
              state.knownAgents.add(json.active_agent);
            }
          }

          if (json.type === "token") {
            aiTextSoFar += json.value;
            aiParagraph.innerHTML = renderMarkdown(aiTextSoFar);
            enhanceCodeBlocks(aiMessageDiv);
            scrollBottom();
          }

          if (json.type === "agent_status" && json.value) {
            const statusInfo = getStatusDisplay(json.value.status || "processing");
            if (aiStatusPill) {
              aiStatusPill.className = `agent-status-pill ${statusInfo.className}`;
              aiStatusPill.textContent = statusInfo.text;
            }
            if (aiAgentBadge && json.value.active_agent) {
              aiAgentBadge.textContent = formatAgentLabel(json.value.active_agent);
            }
            storeAgentStatus(state.activeConversationId, parentMessageId, json.value);
          }

          if (json.type === "done") {
            removeTypingIndicator();
            const finalStatus =
              json.value && typeof json.value === "object"
                ? (json.value.status || "completed")
                : "completed";
            const statusInfo = getStatusDisplay(finalStatus);
            if (aiStatusPill) {
              aiStatusPill.className = `agent-status-pill ${statusInfo.className}`;
              aiStatusPill.textContent = statusInfo.text;
            }
            if (aiAgentBadge && json.value && typeof json.value === "object" && json.value.active_agent) {
              aiAgentBadge.textContent = formatAgentLabel(json.value.active_agent);
              state.knownAgents.add(json.value.active_agent);
            }
            if (json.value && typeof json.value === "object") {
              collectSuggestionsFromPayload(json.value);
              storeAgentStatus(state.activeConversationId, parentMessageId, json.value);
            }
          }
        }
      }

      removeTypingIndicator();

      await loadConversations();

    } catch (err) {
      console.error("Streaming error:", err);
      removeTypingIndicator();
      try {
        const fallback = await queryAgent(
          state.activeConversationId,
          text,
          selectedAgentForMessage
        );
        const fallbackData = fallback?.data || {};
        const fallbackMessage = fallbackData.response || "No response received.";
        aiParagraph.innerHTML = renderMarkdown(fallbackMessage);
        enhanceCodeBlocks(aiMessageDiv);

        const fallbackStatus = fallbackData.agent_status || {};
        const statusInfo = getStatusDisplay(fallbackStatus.status || "completed");
        if (aiStatusPill) {
          aiStatusPill.className = `agent-status-pill ${statusInfo.className}`;
          aiStatusPill.textContent = statusInfo.text;
        }
        if (aiAgentBadge && fallbackStatus.active_agent) {
          aiAgentBadge.textContent = formatAgentLabel(fallbackStatus.active_agent);
          state.knownAgents.add(fallbackStatus.active_agent);
        }
        storeAgentStatus(state.activeConversationId, parentMessageId, fallbackStatus);
        collectSuggestionsFromPayload(fallback);
        showToast("Streaming unavailable, used non-stream agent response", "warning");
      } catch (fallbackErr) {
        console.error("Agent fallback error:", fallbackErr);
        const statusInfo = getStatusDisplay("failed");
        if (aiStatusPill) {
          aiStatusPill.className = `agent-status-pill ${statusInfo.className}`;
          aiStatusPill.textContent = statusInfo.text;
        }
        showToast("Failed to get AI response", "error");
      }
    } finally {
      setSelectedAgent(null);
      isSending = false;
      updateSendButtonState();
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
      state.activeConversationId = data?.id || data?.data?.id;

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
