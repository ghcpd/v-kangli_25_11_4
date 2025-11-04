"""
Demo Script for Task Loop
This script demonstrates the key features programmatically
"""
import requests
import json
import time
from socketio import SimpleClient

BASE_URL = 'http://localhost:5000'

def print_section(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def demo_registration():
    """Demo user registration"""
    print_section("1. User Registration")
    
    users = [
        {'username': 'alice', 'password': 'alice123'},
        {'username': 'bob', 'password': 'bob123'}
    ]
    
    for user in users:
        try:
            response = requests.post(
                f"{BASE_URL}/register",
                data=user,
                allow_redirects=False
            )
            if response.status_code in [200, 302]:
                print(f"✅ Registered user: {user['username']}")
            else:
                print(f"ℹ️  User {user['username']} may already exist")
        except Exception as e:
            print(f"❌ Error registering {user['username']}: {e}")
    
    time.sleep(1)

def demo_login():
    """Demo user login"""
    print_section("2. User Login")
    
    session = requests.Session()
    
    try:
        response = session.post(
            f"{BASE_URL}/login",
            data={'username': 'alice', 'password': 'alice123'},
            allow_redirects=False
        )
        
        if response.status_code == 302 and '/editor' in response.headers.get('Location', ''):
            print("✅ Alice logged in successfully")
            return session
        else:
            print("❌ Login failed")
            return None
    except Exception as e:
        print(f"❌ Error logging in: {e}")
        return None

def demo_document_access(session):
    """Demo document access"""
    print_section("3. Document Access")
    
    if not session:
        print("❌ No active session")
        return
    
    try:
        response = session.get(f"{BASE_URL}/editor")
        if response.status_code == 200:
            print("✅ Successfully accessed collaborative editor")
            print(f"   Response length: {len(response.text)} bytes")
        else:
            print(f"❌ Failed to access editor: {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing editor: {e}")

def demo_version_history(session):
    """Demo version history access"""
    print_section("4. Version History")
    
    if not session:
        print("❌ No active session")
        return
    
    try:
        response = session.get(f"{BASE_URL}/history")
        if response.status_code == 200:
            print("✅ Successfully accessed version history")
            if 'No version history yet' in response.text:
                print("   📝 No versions yet (expected for new document)")
            else:
                print("   📚 Version history contains entries")
        else:
            print(f"❌ Failed to access history: {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing history: {e}")

def demo_file_persistence():
    """Demo file persistence"""
    print_section("5. File Persistence")
    
    files = ['data/users.json', 'data/document.json']
    
    for file_path in files:
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                print(f"✅ {file_path} exists and is valid JSON")
                if 'users.json' in file_path:
                    print(f"   👥 Users registered: {len(data)}")
                elif 'document.json' in file_path:
                    print(f"   📄 Document content length: {len(data.get('content', ''))}")
                    print(f"   📚 Version history entries: {len(data.get('history', []))}")
        except FileNotFoundError:
            print(f"ℹ️  {file_path} not created yet (will be auto-created)")
        except Exception as e:
            print(f"❌ Error reading {file_path}: {e}")

def demo_websocket_connection():
    """Demo WebSocket connection"""
    print_section("6. WebSocket Connection")
    
    print("ℹ️  WebSocket testing requires the server to be running")
    print("   To test WebSocket features:")
    print("   1. Open the editor in a browser")
    print("   2. Open browser console (F12)")
    print("   3. Watch for connection messages")
    print("   4. Edit the document and observe real-time updates")

def demo_conflict_detection():
    """Demo conflict detection"""
    print_section("7. Conflict Detection")
    
    print("ℹ️  To test conflict detection:")
    print("   1. Open editor in two different browsers")
    print("   2. Login as different users (alice and bob)")
    print("   3. Both users edit the same line simultaneously")
    print("   4. Watch for yellow highlight and console warnings")
    print("   5. Check console for conflict details:")
    print("      ⚠️ Conflict detected!")
    print("      Line X was edited by multiple users")

def demo_debounce():
    """Demo debounce mechanism"""
    print_section("8. Debounce Mechanism (400ms)")
    
    print("ℹ️  To verify debounce:")
    print("   1. Open editor in browser")
    print("   2. Open browser's Network tab (F12)")
    print("   3. Type continuously without pausing")
    print("   4. Observe WebSocket messages")
    print("   5. Verify updates are sent ~400ms after you stop typing")
    print("   6. Not sent on every keystroke")

def main():
    """Run all demos"""
    print("\n" + "=" * 60)
    print("  🚀 TASK LOOP - DEMO SCRIPT")
    print("=" * 60)
    print("\n⚠️  Make sure the application is running on http://localhost:5000")
    print("   Start with: python app.py\n")
    
    input("Press Enter to continue...")
    
    # Run demos
    demo_registration()
    session = demo_login()
    demo_document_access(session)
    demo_version_history(session)
    demo_file_persistence()
    demo_websocket_connection()
    demo_conflict_detection()
    demo_debounce()
    
    print_section("Demo Complete!")
    print("\n✨ All core features demonstrated!")
    print("\n📋 Next Steps:")
    print("   1. Open http://localhost:5000 in your browser")
    print("   2. Login as 'alice' (password: alice123)")
    print("   3. Or login as 'bob' (password: bob123)")
    print("   4. Try editing the document")
    print("   5. Open another browser and test collaboration")
    print("   6. Check the version history")
    print("\n" + "=" * 60 + "\n")

if __name__ == '__main__':
    main()
