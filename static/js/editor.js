(() => {
  const textarea = document.getElementById("document-editor");
  const historyList = document.getElementById("history-list");
  const presenceCount = document.getElementById("presence-count");
  const presenceUsers = document.getElementById("presence-users");
  const conflictBanner = document.getElementById("conflict-banner");
  const conflictLineText = document.getElementById("conflict-line");

  const socket = io();

  let suppressRemote = false;
  let debounceHandle = null;
  let lastSentContent = "";

  function computeActiveLine() {
    const caret = textarea.selectionStart || 0;
    const textUpToCaret = textarea.value.substring(0, caret);
    return textUpToCaret.split(/\n/).length;
  }

  function sendUpdate() {
    debounceHandle = null;
    const content = textarea.value;
    if (suppressRemote || content === lastSentContent) {
      return;
    }
    lastSentContent = content;
    socket.emit("document_update", {
      content,
      line: computeActiveLine(),
      client_timestamp: new Date().toISOString(),
    });
  }

  textarea.addEventListener("input", () => {
    if (suppressRemote) {
      return;
    }
    if (debounceHandle) {
      clearTimeout(debounceHandle);
    }
    debounceHandle = setTimeout(sendUpdate, 400);
  });

  textarea.addEventListener("blur", () => {
    if (debounceHandle) {
      clearTimeout(debounceHandle);
      sendUpdate();
    }
  });

  socket.on("connect", () => {
    socket.emit("request_document");
  });

  function renderHistory(history) {
    if (!historyList) {
      return;
    }
    historyList.innerHTML = "";
    history
      .slice()
      .reverse()
      .forEach((entry) => {
        const li = document.createElement("li");
        const title = document.createElement("div");
        title.innerHTML = `<strong>v${entry.version}</strong> by ${entry.username}`;
        li.appendChild(title);
        const time = document.createElement("time");
        time.textContent = new Date(entry.timestamp).toLocaleString();
        li.appendChild(time);
        if (entry.summary) {
          const summary = document.createElement("pre");
          summary.textContent = entry.summary;
          li.appendChild(summary);
        }
        historyList.appendChild(li);
      });
  }

  socket.on("document_state", (payload) => {
    const { content = "", history = [] } = payload || {};
    if (textarea.value !== content) {
      const scroll = textarea.scrollTop;
      const selectionStart = textarea.selectionStart;
      const selectionEnd = textarea.selectionEnd;
      suppressRemote = true;
      textarea.value = content;
      suppressRemote = false;
      textarea.scrollTop = scroll;
      textarea.selectionStart = selectionStart;
      textarea.selectionEnd = selectionEnd;
      lastSentContent = content;
    }
    renderHistory(history);
  });

  socket.on("presence_update", (payload) => {
    if (!payload) return;
    presenceCount.textContent = payload.count ?? 0;
    if (Array.isArray(payload.users)) {
      presenceUsers.textContent = payload.users.join(", ");
    }
  });

  function highlightConflict(line) {
    conflictLineText.textContent = line;
    conflictBanner.hidden = false;
    console.warn(`Conflict detected for line ${line}`);

    const computed = window.getComputedStyle(textarea);
    const lineHeight = parseFloat(computed.lineHeight) || 20;
    const top = Math.max(0, line - 1) * lineHeight;
    const bottom = top + lineHeight;
    const gradient = `linear-gradient(to bottom, transparent ${top}px, rgba(255, 94, 94, 0.35) ${top}px, rgba(255, 94, 94, 0.35) ${bottom}px, transparent ${bottom}px)`;
    const previousBackground = textarea.style.backgroundImage;
    textarea.dataset.prevBackgroundImage = previousBackground;
    textarea.style.backgroundImage = gradient;

    setTimeout(() => {
      conflictBanner.hidden = true;
      const last = textarea.dataset.prevBackgroundImage || "";
      textarea.style.backgroundImage = last;
    }, 2500);
  }

  socket.on("conflict", (payload) => {
    if (!payload) return;
    highlightConflict(payload.line ?? 1);
  });

  window.addEventListener("beforeunload", () => {
    if (debounceHandle) {
      clearTimeout(debounceHandle);
      sendUpdate();
    }
  });
})();
