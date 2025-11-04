/* global bootstrap */
(() => {
  const textarea = document.getElementById("document-text");
  if (!textarea) {
    return;
  }

  const presenceCount = document.getElementById("presence-count");
  const conflictBanner = document.getElementById("conflict-banner");
  const conflictLine = document.getElementById("conflict-line");
  const conflictUsers = document.getElementById("conflict-users");
  const lastUpdate = document.getElementById("last-update");
  const historyTableBody = document.querySelector("#history-table tbody");
  const historyModal = document.getElementById("history-modal");

  const currentUser = window.TaskLoop?.user?.username || "anonymous";
  const socket = io();

  let lastEmittedContent = textarea.value;
  let localChange = false;
  let emitTimer;

  const debounce = (fn, delay) => {
    return (...args) => {
      clearTimeout(emitTimer);
      emitTimer = setTimeout(() => fn(...args), delay);
    };
  };

  const computeLineIndex = () => {
    const cursorIndex = textarea.selectionStart || 0;
    const textUpToCursor = textarea.value.slice(0, cursorIndex);
    return textUpToCursor.split(/\n/).length - 1;
  };

  const refreshHistoryTable = (entries) => {
    if (!historyTableBody) {
      return;
    }
    historyTableBody.innerHTML = "";
    entries.forEach((entry) => {
      const row = document.createElement("tr");
      row.innerHTML = `
        <td>${entry.version ?? ""}</td>
        <td>${entry.username ?? ""}</td>
        <td>${entry.timestamp ?? ""}</td>
        <td><pre class="mb-0 history-diff">${entry.summary ?? ""}</pre></td>
      `;
      historyTableBody.appendChild(row);
    });
  };

  refreshHistoryTable(window.TaskLoop?.initialHistory || []);

  const sendUpdate = () => {
    const content = textarea.value;
    if (content === lastEmittedContent) {
      return;
    }
    const lineIndex = computeLineIndex();
    socket.emit("edit_document", {
      content,
      line: Number.isFinite(lineIndex) ? lineIndex : null
    });
    lastEmittedContent = content;
    localChange = true;
    setTimeout(() => {
      localChange = false;
    }, 250);
  };

  textarea.addEventListener("input", debounce(sendUpdate, 400));

  socket.on("document_bootstrap", (payload) => {
    if (payload?.content != null) {
      textarea.value = payload.content;
      lastEmittedContent = payload.content;
    }
    if (Array.isArray(payload?.history)) {
      refreshHistoryTable(payload.history);
    }
    if (payload?.history?.length) {
      const last = payload.history[payload.history.length - 1];
      lastUpdate.textContent = `Last edit by ${last.username} at ${last.timestamp}`;
    }
  });

  socket.on("document_update", (payload) => {
    if (!localChange && typeof payload?.content === "string") {
      const prevLen = textarea.value.length;
      const selectionStart = textarea.selectionStart;
      const selectionEnd = textarea.selectionEnd;
      const atEnd = selectionStart === prevLen && selectionStart === selectionEnd;
      textarea.value = payload.content;
      if (atEnd) {
        textarea.setSelectionRange(textarea.value.length, textarea.value.length);
      }
    }
    if (Array.isArray(payload?.history)) {
      refreshHistoryTable(payload.history);
    }
    lastEmittedContent = payload?.content ?? lastEmittedContent;
    if (payload?.version) {
      lastUpdate.textContent = `Last edit by ${payload.version.username} at ${payload.version.timestamp}`;
    }
  });

  socket.on("presence_update", (payload) => {
    if (presenceCount && payload?.count != null) {
      presenceCount.textContent = payload.count;
    }
  });

  socket.on("conflict_alert", (payload) => {
    console.warn("Conflict detected", payload);
    if (payload?.line != null && conflictLine) {
      conflictLine.textContent = payload.line + 1;
    }
    if (Array.isArray(payload?.users) && conflictUsers) {
      conflictUsers.textContent = payload.users.join(", ");
    }
    if (conflictBanner) {
      conflictBanner.classList.remove("d-none");
      conflictBanner.style.opacity = "1";
      setTimeout(() => {
        conflictBanner.style.opacity = "0";
        setTimeout(() => conflictBanner.classList.add("d-none"), 300);
      }, 2200);
    }
    textarea.classList.add("conflict");
    setTimeout(() => textarea.classList.remove("conflict"), 1800);
  });

  if (historyModal) {
    historyModal.addEventListener("show.bs.modal", () => {
      fetch("/api/history")
        .then((resp) => resp.json())
        .then((payload) => {
          if (Array.isArray(payload?.history)) {
            refreshHistoryTable(payload.history);
          }
        })
        .catch((err) => console.error("Failed to load history", err));
    });
  }
})();
