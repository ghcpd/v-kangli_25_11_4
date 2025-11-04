# Task Loop - Architecture Documentation

## 🏗️ System Architecture

### Overview
Task Loop is a real-time collaborative document editing application built with Flask and WebSockets. It follows a client-server architecture with persistent storage.

```
┌─────────────────────────────────────────────────────────────┐
│                         Client Side                          │
├─────────────────────────────────────────────────────────────┤
│  Browser                                                     │
│  ├── HTML/CSS (Jinja2 Templates)                           │
│  ├── JavaScript (Socket.IO Client)                         │
│  ├── Debounce Logic (400ms)                                │
│  └── Conflict Visualization                                │
└─────────────────────────────────────────────────────────────┘
                          ↕️ WebSocket/HTTP
┌─────────────────────────────────────────────────────────────┐
│                         Server Side                          │
├─────────────────────────────────────────────────────────────┤
│  Flask Application (app.py)                                 │
│  ├── Flask-Login (Authentication)                          │
│  ├── Flask-SocketIO (Real-time)                           │
│  ├── Route Handlers                                         │
│  ├── WebSocket Event Handlers                              │
│  ├── Conflict Detection Logic                              │
│  └── Version History Management                            │
└─────────────────────────────────────────────────────────────┘
                          ↕️ File I/O
┌─────────────────────────────────────────────────────────────┐
│                      Persistence Layer                       │
├─────────────────────────────────────────────────────────────┤
│  data/                                                       │
│  ├── users.json (User credentials)                         │
│  └── document.json (Content + History)                     │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 Data Flow

### Document Edit Flow
```
1. User types in editor
   ↓
2. Client-side debounce (400ms wait)
   ↓
3. JavaScript emits 'document_edit' via WebSocket
   ↓
4. Server receives event
   ↓
5. Server validates user authentication
   ↓
6. Server loads current document from JSON
   ↓
7. Server creates version record with diff
   ↓
8. Server saves to data/document.json
   ↓
9. Server checks for conflicts (5s window)
   ↓
10. Server broadcasts 'document_update' to all clients
    ↓
11. If conflict detected, emit 'conflict_detected'
    ↓
12. All clients receive update and refresh display
```

### Authentication Flow
```
Registration:
User → /register → Hash password → Save to users.json → Redirect to /login

Login:
User → /login → Verify credentials → Create session → Redirect to /editor

Session:
Cookie-based session (Flask-Login) → @login_required decorator on routes
```

---

## 📦 Component Breakdown

### Backend Components

#### 1. Flask Application (`app.py`)
- **Purpose**: Main application server
- **Framework**: Flask 3.0.0
- **Key Features**:
  - HTTP route handling
  - Session management
  - WebSocket server
  - Business logic

#### 2. Authentication System
- **Library**: Flask-Login 0.6.3
- **Storage**: `data/users.json`
- **Features**:
  - User registration with password hashing
  - Login/logout with session cookies
  - Protected routes with `@login_required`
  - User class implementing `UserMixin`

#### 3. Real-time Communication
- **Library**: Flask-SocketIO 5.3.6
- **Protocol**: WebSocket
- **Events**:
  - `connect` - User joins
  - `disconnect` - User leaves
  - `document_edit` - User edits document
  - `document_update` - Broadcast changes
  - `conflict_detected` - Conflict alert
  - `user_presence` - Update user count

#### 4. Persistence Layer
- **Format**: JSON files
- **Files**:
  - `users.json`: `{user_id: {username, password_hash}}`
  - `document.json`: `{content, history[]}`
- **Operations**:
  - Load on startup
  - Save on every edit
  - Atomic writes (entire file)

#### 5. Version Control
- **Strategy**: Keep last 10 versions
- **Data Structure**:
  ```json
  {
    "username": "alice",
    "timestamp": "2025-11-04T12:34:56Z",
    "diff_summary": "unified diff output",
    "content_preview": "First 100 chars..."
  }
  ```
- **Diff Generation**: Python `difflib` library

#### 6. Conflict Detection
- **Algorithm**: Line-based proximity detection
- **Parameters**:
  - Time window: 5 seconds
  - Line proximity: ±2 lines
- **Data Structure**:
  ```python
  recent_edits = [
    {
      'username': 'alice',
      'line_index': 5,
      'timestamp': 1234567890.123
    }
  ]
  ```

### Frontend Components

#### 1. Templates (Jinja2)
- `base.html` - Base layout with navbar
- `login.html` - Login form
- `register.html` - Registration form
- `editor.html` - Main collaborative editor
- `history.html` - Version history viewer

#### 2. JavaScript Client
- **Socket.IO Client**: CDN loaded (v4.5.4)
- **Key Functions**:
  - `socket.emit('document_edit', data)` - Send updates
  - `socket.on('document_update', handler)` - Receive updates
  - `socket.on('conflict_detected', handler)` - Handle conflicts
  - `getLineIndex()` - Calculate cursor line position

#### 3. Debounce Implementation
```javascript
let debounceTimer = null;

editor.addEventListener('input', function() {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
        socket.emit('document_edit', {...});
    }, 400); // 400ms delay
});
```

#### 4. Conflict Visualization
- **Visual Feedback**:
  - Yellow background flash on textarea
  - Popup notification
  - Console warnings
- **Duration**: 2 seconds for highlight, 5 seconds for notification

---

## 🔐 Security Architecture

### Authentication
- **Password Storage**: Werkzeug hashed (PBKDF2-SHA256)
- **Session Management**: Flask session cookies
- **Session Secret**: Configurable `SECRET_KEY`

### Authorization
- **Protected Routes**: `@login_required` decorator
- **User Context**: `current_user` from Flask-Login
- **Ownership**: Each version records username

### Data Validation
- **Input Sanitization**: Jinja2 auto-escapes HTML
- **SQL Injection**: N/A (no SQL database)
- **XSS Protection**: Template auto-escaping

### Security Recommendations
⚠️ For production:
1. Use environment variables for secrets
2. Enable HTTPS/SSL
3. Implement rate limiting
4. Add CSRF protection
5. Use proper database instead of JSON
6. Implement password policies
7. Add session timeout
8. Enable CORS selectively

---

## 📊 Performance Considerations

### Client-Side Optimization
- **Debouncing**: Reduces network traffic by 90%+
- **Local Updates**: Immediate UI feedback before server response
- **Selective Updates**: Only refresh when content changes

### Server-Side Optimization
- **Event-driven**: Non-blocking WebSocket operations
- **Memory Management**: Recent edits limited to 20 entries
- **History Pruning**: Only keep 10 versions
- **Broadcast Efficiency**: Single emit to all clients

### Scaling Limitations
Current architecture limitations:
- **Single Server**: No horizontal scaling
- **In-Memory State**: Lost on restart
- **File-based Storage**: No concurrent writes protection
- **No Sharding**: All data on one machine

**To Scale:**
1. Use Redis for shared state (active users, recent edits)
2. Use PostgreSQL or MongoDB for persistence
3. Implement message queue (RabbitMQ, Redis Pub/Sub)
4. Add load balancer with sticky sessions
5. Use Redis adapter for Socket.IO

---

## 🧪 Testing Architecture

### Test Structure
```
tests/
└── test_app.py
    ├── Unit Tests (functions)
    ├── Integration Tests (routes)
    └── End-to-End Tests (workflows)
```

### Test Categories
1. **Authentication Tests**: Registration, login, logout
2. **Persistence Tests**: File I/O, JSON validity
3. **Version Control Tests**: History tracking, limits
4. **Conflict Detection Tests**: Algorithm verification
5. **Access Control Tests**: Protected routes

### Test Fixtures
- Temporary data directory
- Test client with session
- Mock users and documents

---

## 🔧 Configuration

### Environment Variables
```bash
FLASK_APP=app.py
FLASK_ENV=development  # or production
SECRET_KEY=your-secret-key
```

### Application Settings
```python
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['TESTING'] = False
```

### SocketIO Settings
```python
socketio = SocketIO(
    app,
    cors_allowed_origins="*",  # Restrict in production
    async_mode='eventlet'       # Or 'threading', 'gevent'
)
```

---

## 📈 Monitoring & Logging

### Current Logging
- Server startup messages
- Connection/disconnection events
- Document update logs
- Console warnings for conflicts

### Recommended Additions
1. **Application Logs**: Rotating file handler
2. **Error Tracking**: Sentry or similar
3. **Performance Metrics**: Response times, event counts
4. **User Analytics**: Active users, edit frequency
5. **Storage Monitoring**: File size, version count

---

## 🚀 Deployment Architecture

### Development
```
Local Machine → Python venv → Flask dev server → localhost:5000
```

### Docker Deployment
```
Dockerfile → Build image → Run container → Expose port 5000
                            ├── Mount data/ volume
                            └── Network: bridge
```

### Production (Recommended)
```
Internet → Nginx (Reverse Proxy + SSL)
            ↓
       Gunicorn + Eventlet (WSGI Server)
            ↓
       Flask-SocketIO Application
            ↓
       PostgreSQL + Redis
            ↓
       Persistent Storage
```

---

## 🎯 Design Decisions

### Why JSON over Database?
- ✅ Zero setup required
- ✅ Human-readable data
- ✅ Easy to debug
- ✅ Portable across systems
- ❌ Not suitable for production scale
- ❌ No transactions or locks
- ❌ Poor concurrent write performance

### Why Last Write Wins (LWW)?
- ✅ Simple to implement
- ✅ No complex merge logic
- ✅ Predictable behavior
- ❌ Can lose data
- ❌ No operational transformation
- ❌ Not suitable for critical documents

### Why 400ms Debounce?
- Balance between responsiveness and efficiency
- Average typing speed: 200-300 chars/min (~200-300ms/char)
- 400ms feels instant to users but reduces traffic significantly

### Why 5-Second Conflict Window?
- Long enough to catch simultaneous edits
- Short enough to not flag unrelated edits
- Can be adjusted based on user behavior

---

## 📚 Technology Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Backend Framework | Flask | 3.0.0 | Web application framework |
| Authentication | Flask-Login | 0.6.3 | User session management |
| Real-time | Flask-SocketIO | 5.3.6 | WebSocket communication |
| Async Runtime | Eventlet | 0.35.1 | Non-blocking I/O |
| Security | Werkzeug | 3.0.1 | Password hashing |
| Frontend | HTML/CSS/JS | - | User interface |
| WebSocket Client | Socket.IO | 4.5.4 | Client-side WebSocket |
| Testing | pytest | 7.4.3 | Test framework |
| Containerization | Docker | - | Deployment packaging |

---

**Architecture Version**: 1.0  
**Last Updated**: November 4, 2025
