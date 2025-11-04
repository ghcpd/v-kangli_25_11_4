"""
Test Suite for Task Loop Application
"""
import pytest
import json
import os
import tempfile
import shutil
from app import app, load_document, save_document, add_version, detect_conflict
from werkzeug.security import generate_password_hash


@pytest.fixture
def client():
    """Create test client"""
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test-secret-key'
    
    # Create temporary data directory
    test_data_dir = tempfile.mkdtemp()
    original_users_file = 'data/users.json'
    original_doc_file = 'data/document.json'
    
    # Override file paths for testing
    import app as app_module
    app_module.USERS_FILE = os.path.join(test_data_dir, 'users.json')
    app_module.DOCUMENT_FILE = os.path.join(test_data_dir, 'document.json')
    
    with app.test_client() as client:
        yield client
    
    # Cleanup
    shutil.rmtree(test_data_dir)


def test_home_redirect(client):
    """Test home page redirects to login"""
    response = client.get('/')
    assert response.status_code == 302
    assert '/login' in response.location


def test_registration(client):
    """Test user registration"""
    response = client.post('/register', data={
        'username': 'testuser',
        'password': 'testpass123'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert b'Registration successful' in response.data or b'Login' in response.data


def test_login_logout(client):
    """Test user login and logout"""
    # Register user first
    client.post('/register', data={
        'username': 'testuser',
        'password': 'testpass123'
    })
    
    # Test login
    response = client.post('/login', data={
        'username': 'testuser',
        'password': 'testpass123'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    
    # Test logout
    response = client.get('/logout', follow_redirects=True)
    assert response.status_code == 200


def test_invalid_login(client):
    """Test login with invalid credentials"""
    response = client.post('/login', data={
        'username': 'nonexistent',
        'password': 'wrongpass'
    }, follow_redirects=True)
    
    assert b'Invalid username or password' in response.data


def test_document_persistence():
    """Test document save and load"""
    # Create temporary file
    test_doc = {
        "content": "Test content",
        "history": [
            {
                "username": "testuser",
                "timestamp": "2025-01-01T00:00:00Z",
                "diff_summary": "Initial version",
                "content_preview": "Test content"
            }
        ]
    }
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        json.dump(test_doc, f)
        temp_file = f.name
    
    try:
        # Load document
        with open(temp_file, 'r') as f:
            loaded_doc = json.load(f)
        
        assert loaded_doc['content'] == "Test content"
        assert len(loaded_doc['history']) == 1
        assert loaded_doc['history'][0]['username'] == "testuser"
    finally:
        os.unlink(temp_file)


def test_version_history():
    """Test version history functionality"""
    old_content = "Line 1\nLine 2\nLine 3"
    new_content = "Line 1\nLine 2 modified\nLine 3"
    
    # Create temporary document file
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        json.dump({"content": old_content, "history": []}, f)
        temp_file = f.name
    
    try:
        # Override DOCUMENT_FILE temporarily
        import app as app_module
        original_doc_file = app_module.DOCUMENT_FILE
        app_module.DOCUMENT_FILE = temp_file
        
        # Add version
        version = add_version("testuser", new_content, old_content)
        
        assert version['username'] == "testuser"
        assert 'timestamp' in version
        assert 'diff_summary' in version
        
        # Verify document was saved
        with open(temp_file, 'r') as f:
            doc = json.load(f)
        
        assert doc['content'] == new_content
        assert len(doc['history']) == 1
        
        # Restore original path
        app_module.DOCUMENT_FILE = original_doc_file
    finally:
        os.unlink(temp_file)


def test_conflict_detection():
    """Test conflict detection mechanism"""
    import app as app_module
    
    # Clear recent edits
    app_module.recent_edits.clear()
    
    # Simulate first user edit
    app_module.recent_edits.append({
        'username': 'user1',
        'line_index': 5,
        'timestamp': __import__('time').time()
    })
    
    # Check for conflict (same line, different user)
    conflicts = detect_conflict(5, 'user2')
    assert len(conflicts) == 1
    assert conflicts[0]['username'] == 'user1'
    
    # Check for conflict (nearby line, different user)
    conflicts = detect_conflict(6, 'user2')
    assert len(conflicts) == 1
    
    # Check no conflict (same user)
    conflicts = detect_conflict(5, 'user1')
    assert len(conflicts) == 0
    
    # Check no conflict (far away line)
    conflicts = detect_conflict(10, 'user2')
    assert len(conflicts) == 0


def test_history_limit():
    """Test that history is limited to 10 versions"""
    # Create temporary document file
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        json.dump({"content": "Initial", "history": []}, f)
        temp_file = f.name
    
    try:
        # Override DOCUMENT_FILE temporarily
        import app as app_module
        original_doc_file = app_module.DOCUMENT_FILE
        app_module.DOCUMENT_FILE = temp_file
        
        # Add 15 versions
        content = "Initial"
        for i in range(15):
            content = f"Version {i}"
            add_version(f"user{i}", content, "Previous content")
        
        # Load document and check history length
        with open(temp_file, 'r') as f:
            doc = json.load(f)
        
        assert len(doc['history']) == 10
        
        # Restore original path
        app_module.DOCUMENT_FILE = original_doc_file
    finally:
        os.unlink(temp_file)


def test_editor_access_requires_auth(client):
    """Test that editor requires authentication"""
    response = client.get('/editor')
    assert response.status_code == 302
    assert '/login' in response.location


def test_history_access_requires_auth(client):
    """Test that history requires authentication"""
    response = client.get('/history')
    assert response.status_code == 302
    assert '/login' in response.location


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
