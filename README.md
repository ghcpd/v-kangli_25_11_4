# Task Loop

A real-time collaborative document editing web application that allows multiple users to edit the same text simultaneously.

![Task Loop](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)
![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Flask](https://img.shields.io/badge/Flask-3.0.0-lightgrey)
![License](https://img.shields.io/badge/License-MIT-yellow)

## ✨ Features

- 🔐 **User Authentication** - Secure registration and login system
- 🤝 **Real-time Collaboration** - Multiple users can edit simultaneously
- 👥 **User Presence** - See who's currently online
- ⚡ **WebSocket Communication** - Instant updates via Flask-SocketIO
- 🕒 **Version History** - Track the last 10 document versions
- ⚠️ **Conflict Detection** - Automatic detection and visualization of editing conflicts
- 💾 **Persistent Storage** - JSON-based document and user data storage
- ⏱️ **Debounce Mechanism** - 400ms debounce to optimize network traffic
- 🎨 **Modern UI** - Clean and responsive interface

## 🚀 Quick Start

### Option 1: Manual Setup

#### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

#### Linux/Mac Setup
```bash
# Clone the repository
git clone https://github.com/ghcpd/v-kangli_25_11_4.git
cd v-kangli_25_11_4

# Run setup script
chmod +x setup.sh
./setup.sh

# Activate virtual environment
source venv/bin/activate

# Run the application
python app.py
```

#### Windows Setup
```batch
# Clone the repository
git clone https://github.com/ghcpd/v-kangli_25_11_4.git
cd v-kangli_25_11_4

# Run setup script
setup.bat

# Activate virtual environment
venv\Scripts\activate

# Run the application
python app.py
```

### Option 2: Docker

```bash
# Build the Docker image
docker build -t task-loop .

# Run the container
docker run -p 5000:5000 -v $(pwd)/data:/app/data task-loop
```

The application will be available at `http://localhost:5000`

## 📋 Project Structure

```
v-kangli_25_11_4/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker configuration
├── setup.sh / setup.bat        # Setup scripts
├── run_test.sh / run_test.bat  # Test runner scripts
├── TEST_REPORT_TEMPLATE.md     # Test report template
├── README.md                   # This file
├── data/                       # Data directory (auto-created)
│   ├── users.json             # User credentials
│   └── document.json          # Document content and history
├── templates/                  # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── editor.html
│   └── history.html
├── static/                     # Static assets (CSS, JS)
└── tests/                      # Test suite
    └── test_app.py
```

## 🧪 Testing

### Run Tests

#### Linux/Mac
```bash
chmod +x run_test.sh
./run_test.sh
```

#### Windows
```batch
run_test.bat
```

### Test Coverage

The test suite includes:
- Authentication tests (registration, login, logout)
- Document persistence tests
- Version history tests
- Conflict detection tests
- Access control tests

## 📖 Usage Guide

### 1. Registration
- Navigate to `http://localhost:5000`
- Click "Register here"
- Create a username and password
- You'll be redirected to the login page

### 2. Login
- Enter your credentials
- You'll be redirected to the collaborative editor

### 3. Editing Documents
- Start typing in the editor
- Changes are automatically saved after 400ms of inactivity
- Other users see your changes in real-time
- Check the "Online Users" indicator to see who's connected

### 4. Version History
- Click "History" in the navigation bar
- View the last 10 document versions
- See who made each edit and when
- Expand "View Changes" to see the diff

### 5. Conflict Handling
- If two users edit the same/nearby lines within 5 seconds, a conflict is detected
- The editor background flashes yellow
- A notification appears in the corner
- Console logs show conflict details

## 🔧 Configuration

### Environment Variables
You can customize the application by setting these environment variables:

```bash
export FLASK_APP=app.py
export FLASK_ENV=development  # or production
export SECRET_KEY=your-secret-key-here
```

### File Paths
Default data files are stored in the `data/` directory:
- `data/users.json` - User credentials
- `data/document.json` - Document content and history

## 🏗️ Architecture

### Backend
- **Framework:** Flask 3.0.0
- **Authentication:** Flask-Login
- **Real-time:** Flask-SocketIO
- **Storage:** JSON files

### Frontend
- **Templates:** Jinja2
- **Real-time:** Socket.IO client
- **Styling:** CSS3 with gradients and animations
- **Debouncing:** JavaScript timer-based implementation

### Data Flow
1. User types in editor
2. 400ms debounce delay
3. Client emits `document_edit` event via WebSocket
4. Server receives, processes, and saves to JSON
5. Server broadcasts `document_update` to all clients
6. Clients update their editor content
7. Conflict detection runs server-side
8. Conflicts trigger `conflict_detected` event

## 🔐 Security Notes

⚠️ **For Production Use:**

1. Change the `SECRET_KEY` in `app.py`
2. Use environment variables for sensitive data
3. Implement proper password policies
4. Add HTTPS/SSL support
5. Use a proper database (PostgreSQL, MongoDB)
6. Implement rate limiting
7. Add input sanitization
8. Enable CORS only for trusted domains

## 📊 Performance

- **Debounce:** 400ms client-side
- **Conflict Window:** 5 seconds
- **History Limit:** 10 versions
- **WebSocket:** Bi-directional real-time communication
- **Strategy:** Last Write Wins (LWW)

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Find process using port 5000
lsof -i :5000  # Linux/Mac
netstat -ano | findstr :5000  # Windows

# Kill the process or change the port in app.py
```

### Dependencies Installation Failed
```bash
# Upgrade pip
pip install --upgrade pip

# Install dependencies one by one
pip install Flask==3.0.0
pip install Flask-Login==0.6.3
# ... etc
```

### WebSocket Connection Failed
- Check firewall settings
- Ensure port 5000 is accessible
- Verify Flask-SocketIO is installed correctly
- Check browser console for errors

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Authors

- **Task Loop Team** - Initial work

## 🙏 Acknowledgments

- Flask community for excellent documentation
- Socket.IO for real-time communication
- Contributors and testers

## 📞 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing issues for solutions
- Refer to the test report template for debugging

## 🗺️ Roadmap

- [ ] Rich text editing (bold, italic, etc.)
- [ ] Document export (PDF, Markdown)
- [ ] User avatars and profiles
- [ ] Multiple documents per user
- [ ] Document sharing and permissions
- [ ] Real-time cursor positions
- [ ] Chat functionality
- [ ] Mobile app
- [ ] Cloud deployment guides
- [ ] Performance monitoring

---

**Built with ❤️ for collaborative editing**