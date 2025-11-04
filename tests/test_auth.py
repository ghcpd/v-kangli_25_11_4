
def test_registration_and_login_flow(app, client, auth_helper):
    response = client.get("/register")
    assert response.status_code == 200

    register_response = auth_helper.register("carol", "password123")
    assert register_response.status_code == 200
    assert b"Registration successful" in register_response.data

    login_response = auth_helper.login("carol", "password123")
    assert login_response.status_code == 200
    assert b"Collaborative Document" in login_response.data

    history_response = client.get("/api/history")
    assert history_response.status_code == 200



def test_login_required_redirects(client):
    response = client.get("/api/document", follow_redirects=False)
    assert response.status_code in (301, 302)
    assert "/login" in response.headers["Location"]
