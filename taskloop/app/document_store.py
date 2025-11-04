import json
from pathlib import Path
from datetime import datetime, timezone
from typing import List, Dict, Any

DATA_FILE = Path(__file__).resolve().parent.parent.parent / 'data' / 'document.json'
CONFLICT_THRESHOLD_SECONDS = 5

class DocumentStore:
    def __init__(self):
        self.content = ''
        self.history: List[Dict[str, Any]] = []
        self.line_last_edit: Dict[int, Dict[str, Any]] = {}  # line_index -> {user, timestamp}
        self._load()

    def _load(self):
        if DATA_FILE.exists():
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.content = data.get('content', '')
            self.history = data.get('history', [])
        else:
            self._persist()

    def _persist(self):
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump({
                'content': self.content,
                'history': self.history[-10:]
            }, f, ensure_ascii=False, indent=2)

    def compute_line_changes(self, old: str, new: str) -> List[int]:
        old_lines = old.split('\n')
        new_lines = new.split('\n')
        max_len = max(len(old_lines), len(new_lines))
        changed = []
        for i in range(max_len):
            o = old_lines[i] if i < len(old_lines) else ''
            n = new_lines[i] if i < len(new_lines) else ''
            if o != n:
                changed.append(i)
        return changed

    def diff_summary(self, changed_lines: List[int]) -> str:
        if not changed_lines:
            return 'No changes'
        if len(changed_lines) == 1:
            return f'Line {changed_lines[0]+1} updated'
        return f'Lines {", ".join(str(i+1) for i in changed_lines)} updated'

    def apply_edit(self, new_content: str, user: str) -> Dict[str, Any]:
        old_content = self.content
        if new_content == old_content:
            return {'changed_lines': [], 'conflicts': []}
        changed_lines = self.compute_line_changes(old_content, new_content)
        timestamp = datetime.utcnow().replace(tzinfo=timezone.utc).isoformat()

        # Conflict detection
        conflicts = []
        for line_idx in changed_lines:
            last = self.line_last_edit.get(line_idx)
            if last:
                last_ts = datetime.fromisoformat(last['timestamp'])
                now_ts = datetime.fromisoformat(timestamp)
                if (now_ts - last_ts).total_seconds() <= CONFLICT_THRESHOLD_SECONDS and last['user'] != user:
                    conflicts.append({'line': line_idx, 'previous_user': last['user'], 'current_user': user})
            self.line_last_edit[line_idx] = {'user': user, 'timestamp': timestamp}

        summary = self.diff_summary(changed_lines)
        self.content = new_content
        self.history.append({
            'user': user,
            'timestamp': timestamp,
            'summary': summary
        })
        self.history = self.history[-10:]
        self._persist()
        return {'changed_lines': changed_lines, 'conflicts': conflicts, 'summary': summary}

    def get_state(self) -> Dict[str, Any]:
        return {'content': self.content, 'history': self.history}

store = DocumentStore()
