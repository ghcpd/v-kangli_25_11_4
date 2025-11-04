const socket = io({ withCredentials: true });
const editor = document.getElementById('editor');
const countSpan = document.getElementById('count');
const historyDiv = document.getElementById('history');
let debounceTimer = null;
let lastContentSent = editor.value;

function sendEdit() {
  const content = editor.value;
  if (content === lastContentSent) return;
  lastContentSent = content;
  socket.emit('edit', { content });
}

editor.addEventListener('input', () => {
  if (debounceTimer) clearTimeout(debounceTimer);
  debounceTimer = setTimeout(sendEdit, 400);
});

socket.on('presence', data => {
  countSpan.textContent = data.count;
});

socket.on('update', data => {
  if (document.activeElement !== editor) {
    editor.value = data.content;
    lastContentSent = data.content;
  }
  historyDiv.innerHTML = '';
  data.history.forEach(item => {
    const div = document.createElement('div');
    div.innerHTML = `<strong>${item.user}</strong> - ${item.timestamp}<br/>${item.summary}`;
    historyDiv.appendChild(div);
  });
});

socket.on('conflict', data => {
  console.warn('Conflict detected:', data);
  const lines = editor.value.split('\n');
  const conflictLines = new Set(data.conflicts.map(c => c.line));
  // Reconstruct with highlighting markers (simple approach: add markers inline)
  const reconstructed = lines.map((line, idx) => {
    if (conflictLines.has(idx)) {
      return line; // we rely on CSS highlight by wrapping temporarily
    }
    return line;
  }).join('\n');
  editor.value = reconstructed;
  // Visual highlight: apply class to textarea (simplified global highlight)
  if (conflictLines.size > 0) {
    editor.classList.add('conflict');
    setTimeout(() => editor.classList.remove('conflict'), 1500);
  }
});
