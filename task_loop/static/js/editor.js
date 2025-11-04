(function () {
  const socket = io();
  const editor = document.getElementById('editor');
  const presenceIndicator = document.getElementById('presence-indicator');
  const historyList = document.getElementById('history-list');
  const conflictBanner = document.getElementById('conflict-banner');
  const conflictLine = document.getElementById('conflict-line');
  const username = window.__TASK_LOOP__?.username || 'anonymous';

  const debounceMs = 400;
  let localContent = editor.value;
  let timer = null;
  let suppressInput = false;

  function diffLines(before, after) {
    const oldLines = before.split(/\n/);
    const newLines = after.split(/\n/);
    const maxLen = Math.max(oldLines.length, newLines.length);
    const changed = [];
    for (let i = 0; i < maxLen; i += 1) {
      if (oldLines[i] !== newLines[i]) {
        changed.push(i);
      }
    }
    return changed;
  }

  function refreshHistory(history) {
    if (!historyList) return;
    historyList.innerHTML = '';
    [...history].reverse().forEach((entry) => {
      const item = document.createElement('li');
      item.innerHTML = `<strong>${entry.username}</strong> &mdash; ${entry.timestamp}<br>${entry.summary}`;
      historyList.appendChild(item);
    });
  }

  function triggerConflict(conflicts) {
    if (!conflicts || conflicts.length === 0) return;
    const first = conflicts[0];
    console.warn('Conflict detected', conflicts);
    conflictLine.textContent = String((first.line ?? 0) + 1);
    conflictBanner.classList.remove('hidden');
    editor.classList.add('conflict-highlight');
    setTimeout(() => {
      conflictBanner.classList.add('hidden');
      editor.classList.remove('conflict-highlight');
    }, 3000);
  }

  function syncContent(content) {
    if (content === editor.value) {
      localContent = content;
      return;
    }
    suppressInput = true;
    editor.value = content;
    suppressInput = false;
    localContent = content;
  }

  function sendUpdate() {
    if (!socket.connected) return;
    const content = editor.value;
    if (content === localContent) return;
    const changedLines = diffLines(localContent, content);
    socket.emit('document:update', {
      content,
      username,
      changed_lines: changedLines,
    });
    localContent = content;
  }

  editor.addEventListener('input', () => {
    if (suppressInput) return;
    if (timer) {
      clearTimeout(timer);
    }
    timer = setTimeout(sendUpdate, debounceMs);
  });

  socket.on('connect', () => {
    socket.emit('history:request');
  });

  socket.on('document:sync', (payload) => {
    if (payload?.content !== undefined) {
      syncContent(payload.content);
    }
    if (payload?.version && historyList) {
      socket.emit('history:request');
    }
  });

  socket.on('history:update', (payload) => {
    if (payload?.history) {
      refreshHistory(payload.history);
    }
  });

  socket.on('presence:update', (payload) => {
    if (presenceIndicator && payload?.active_users !== undefined) {
      presenceIndicator.textContent = `Online: ${payload.active_users}`;
    }
  });

  socket.on('document:conflict', (payload) => {
    triggerConflict(payload?.conflicts);
  });

  socket.on('document:error', (payload) => {
    console.error('Server error', payload);
  });
})();
