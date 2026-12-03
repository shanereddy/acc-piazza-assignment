from datetime import timedelta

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
    
# TC20
def test_most_active_post_TC20(client, all_seeded_posts):
    mary_post_id = all_seeded_posts["Mary"]["post_id"]
    
    client.headers["Authorization"] = f"Bearer {all_seeded_posts["Olga"]["token"]}"
    response = client.get("/topics/Tech/most-active")
    
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["id"] == mary_post_id