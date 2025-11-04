# Task Loop - Quick Start Guide

## 🎯 Get Started in 3 Minutes

### Step 1: Setup (Choose One)

#### Option A: Windows
```batch
setup.bat
```

#### Option B: Linux/Mac
```bash
chmod +x setup.sh
./setup.sh
```

#### Option C: Docker
```bash
docker build -t task-loop .
docker run -p 5000:5000 -v $(pwd)/data:/app/data task-loop
```

### Step 2: Run

```bash
# Activate virtual environment (if not using Docker)
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

python app.py
```

### Step 3: Access

Open your browser and go to: **http://localhost:5000**

---

## 🧪 Run Tests

```bash
# Windows
run_test.bat

# Linux/Mac
chmod +x run_test.sh
./run_test.sh
```

---

## 📚 Key Features to Try

1. **Register** - Create a new account
2. **Login** - Access the collaborative editor
3. **Edit** - Type something and see it save automatically
4. **Collaborate** - Open another browser window, login as different user
5. **View History** - Click "History" to see version timeline
6. **Test Conflicts** - Edit the same line with two users simultaneously

---

## 🔑 Technical Highlights

- ✅ Real-time sync via WebSockets
- ✅ 400ms debounce to reduce network traffic
- ✅ Last 10 versions tracked with diffs
- ✅ Conflict detection within 5 seconds
- ✅ User presence indicator
- ✅ Session-based authentication
- ✅ JSON persistence (no database required)

---

## 📁 Important Files

- `app.py` - Main application
- `templates/editor.html` - Collaborative editor UI
- `data/document.json` - Document content & history
- `data/users.json` - User credentials
- `tests/test_app.py` - Test suite

---

## 🆘 Troubleshooting

**Port 5000 in use?**
```python
# Edit app.py, line at the end:
socketio.run(app, host='0.0.0.0', port=5001, debug=True)
```

**Dependencies failed?**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Can't connect?**
- Check firewall settings
- Verify port 5000 is open
- Check browser console for errors

---

## 🎓 How It Works

1. **Client** types in textarea
2. **Debounce** waits 400ms for more input
3. **WebSocket** sends update to server
4. **Server** saves to JSON + broadcasts to all clients
5. **Clients** receive update and refresh their view
6. **Conflict Detection** checks if multiple users edited nearby lines
7. **Version History** stores last 10 changes with diffs

---

## 💡 Best Practices

- Use different browsers/incognito for multi-user testing
- Monitor browser console for conflict warnings
- Check `data/document.json` to see persistence
- Review `data/users.json` for registered accounts

---

**Ready to collaborate? Start the app and invite your team! 🚀**
