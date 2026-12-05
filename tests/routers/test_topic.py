from datetime import timedelta
from conftest import POST
from time import sleep

# most_active_post
# 401
def test_most_active_post_route_unauthenticated(client):
    response = client.get("/topics/Tech/most-active")
    
    assert response.status_code == 401
    
# 422
def test_most_active_post_invalid_topic(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.get("/topics/TechAndSport/most-active")
    
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][1] == "topic"
    assert response.json()["detail"][0]["msg"] == "Input should be 'Politics', 'Health', 'Sport' or 'Tech'"

# 200
def test_most_active_post_successful_no_posts(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.get("/topics/Tech/most-active")
    
    assert response.status_code == 200
    assert response.json() == []
    
def test_most_active_post_successful_no_expired_posts(client, auth_users, sample_posts, fake_clock):
    fake_clock.change_now(fake_clock.now + timedelta(minutes=20))
    
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.get("/topics/Sport/most-active")
    
    assert response.status_code == 200
    assert response.json() == []

def test_most_active_post_successful(client, auth_users, sample_posts):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.get("/topics/Sport/most-active")
    
    assert response.status_code == 200
    body =  response.json()
    assert len(body) == 1
    assert body[0]["id"] == sample_posts[0]["id"]
    
def test_most_active_post_ranking_newest_creation_timestamp(client, auth_users, fake_clock):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    post1 = client.post("/posts", json={**POST, "topics": ["Sport"]}).json()
    
    # create post before post1
    fake_clock.change_now(fake_clock.now - timedelta(minutes=5))
    post2 = client.post("/posts", json={**POST, "topics": ["Sport"]}).json()
    
    response = client.get("/topics/Sport/most-active")
    
    assert response.status_code == 200
    assert response.json()[0]["id"] == post1["id"]

def test_most_active_post_ranking_lowest_post_identifier(client, auth_users, fake_clock):
    fake_clock.change_now(fake_clock.now - timedelta(minutes=5))
    
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    # Allocated the same created_at
    post1 = client.post("/posts", json={**POST, "topics": ["Sport"]}).json()
    post2 = client.post("/posts", json={**POST, "topics": ["Sport"]}).json()
    assert post1["created_at"] == post2["created_at"]
    
    response = client.get("/topics/Sport/most-active")
    
    assert response.status_code == 200
    assert response.json()[0]["id"] == post1["id"]
    
def test_most_active_post_ranking_highest_reaction(client, auth_users, fake_clock):
    fake_clock.change_now(fake_clock.now - timedelta(minutes=5))
    
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    # Allocated the same created_at
    post1 = client.post("/posts", json={**POST, "topics": ["Sport"]}).json()
    post2 = client.post("/posts", json={**POST, "topics": ["Sport"]}).json()
    assert post1["created_at"] == post2["created_at"]
    
    client.headers["Authorization"] = f"Bearer {auth_users["Nick"]["token"]}"
    client.put(f"/posts/{post2["id"]}/reaction", json={"value": "like"})
    
    response = client.get("/topics/Sport/most-active")
    
    assert response.status_code == 200
    assert response.json()[0]["id"] == post2["id"]

# TC20
def test_most_active_post_TC20(client, all_seeded_posts):
    mary_post_id = all_seeded_posts["Mary"]["post_id"]
    
    client.headers["Authorization"] = f"Bearer {all_seeded_posts["Olga"]["token"]}"
    response = client.get("/topics/Tech/most-active")
    
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["id"] == mary_post_id