from fastapi.testclient import TestClient

from conftest import USERS, POST

def test_data_survives_new_application(app_factory):
    with TestClient(app_factory()) as first:
        # Register a user, login and retrieve a token
        reg_response = first.post("/auth/register", json=USERS["Nick"])
        assert reg_response.status_code == 201
        user_id = reg_response.json()["id"]
        
        login_response = first.post("/auth/login", json=USERS["Nick"])
        token = login_response.json()["access_token"]
        
        # Create a post
        first.headers["Authorization"] = f"Bearer {token}"
        post_response = first.post("/posts", json=POST)
        assert post_response.status_code == 201
        body = post_response.json()
    # A second app and new sessions use the same file within this test.
    with TestClient(app_factory()) as restarted:
        # Retrieve the same post as created before the restart
        restarted.headers["Authorization"] = f"Bearer {token}"
        assert restarted.get(f"/posts/{body['id']}").json() == body