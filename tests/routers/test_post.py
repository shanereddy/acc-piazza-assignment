import pytest
from datetime import datetime, timedelta, timezone
from conftest import POST, HEALTH_POST, COMMENT, post_expires_at

# create_post
# 401
def test_create_post_route_unauthenticated(client):
    assert client.post("/posts", json=POST).status_code == 401

# 422 validation errors
def test_create_post_invalid_title_input(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.post("/posts", json={**POST, "title": ""})
    
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][1] == "title"
    assert response.json()["detail"][0]["msg"] == "String should have at least 1 character"

def test_create_post_invalid_body_input(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.post("/posts", json={**POST, "body": ""})
    
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][1] == "body"
    assert response.json()["detail"][0]["msg"] == "String should have at least 1 character"

def test_create_post_invalid_topic_input(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.post("/posts", json={**POST, "topics": [""]})
    
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][1] == "topics"
    assert response.json()["detail"][0]["msg"] == "Input should be 'Politics', 'Health', 'Sport' or 'Tech'"
    
def test_create_post_invalid_expires_at_input(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    expires_at = (datetime.now(timezone.utc) - timedelta(minutes=10))
    response = client.post("/posts", json={**POST, "expires_at": expires_at.isoformat()})
    
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][1] == "expires_at"
    assert response.json()["detail"][0]["msg"] == f"Value error, {expires_at} must be in the future"
    
def test_create_post_invalid_no_timezone_expires_at_input(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    expires_at = (datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(minutes=10))
    response = client.post("/posts", json={**POST, "expires_at": expires_at.isoformat()})
    
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][1] == "expires_at"
    assert response.json()["detail"][0]["msg"] == "Input should have timezone info"
    
# 201 Created
def test_create_post_valid_input(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.post("/posts", json=POST)
    
    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["user_id"] == auth_users["Olga"]["user_id"]
    assert body["title"] == POST["title"]
    assert body["body"] == POST["body"]
    assert body["topics"] == POST["topics"]
    assert body["expires_at"] == post_expires_at.replace(tzinfo=None).isoformat()
    assert body["likes"] == 0
    assert body["dislikes"] == 0
    assert body["comments"] == []
    assert body["status"] == "Live"
    
def test_create_post_valid_input_multple_topics(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.post("/posts", json={**POST, "topics": ["Tech", "Sport"]})
    
    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["topics"] == ["Sport", "Tech"]
    
# get_posts
# 401
def test_get_posts_route_unauthenticated(client):
    assert client.get("/posts").status_code == 401
    
# 422 validation errors
def test_get_posts_invalid_topic(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.get("/posts?topic=NoName")
    
    assert response.status_code == 422
    
def test_get_posts_invalid_status(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.get("/posts?status=Dead")
    
    assert response.status_code == 422

# 200
def test_get_posts_all(client, auth_users, sample_posts):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.get("/posts")
    
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2
    assert body[0]["id"] == sample_posts[0]["id"]
    assert body[0]["user_id"] == sample_posts[0]["user_id"]
    assert body[0]["title"] == sample_posts[0]["title"]
    assert body[0]["body"] == sample_posts[0]["body"]
    assert body[0]["topics"] == sample_posts[0]["topics"]
    assert body[0]["expires_at"] == sample_posts[0]["expires_at"]
    assert body[0]["likes"] == 0
    assert body[0]["dislikes"] == 0
    assert body[0]["comments"] == []
    assert body[0]["status"] == "Live"
    
def test_get_posts_browse_topic(client, auth_users, sample_posts):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.get("/posts?topic=Sport")
    
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["id"] == sample_posts[0]["id"]
    
def test_get_posts_browse_status_live(client, auth_users, sample_posts, fake_clock):
    fake_clock.change_now(fake_clock.now + timedelta(minutes=20))
    
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.get("/posts?status=Live")
    
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["id"] == sample_posts[1]["id"]
    
def test_get_posts_browse_status_expired(client, auth_users, sample_posts, fake_clock):
    fake_clock.change_now(fake_clock.now + timedelta(minutes=20))
    
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.get("/posts?status=Expired")
    
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["id"] == sample_posts[0]["id"]
    
# get_post
# 401
def test_get_post_route_unauthenticated(client):
    assert client.get("/posts/1").status_code == 401

# 404
def test_get_post_invalid_post_id(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.get("/posts/99999999")
    
    assert response.status_code == 404

# 200
def test_get_post_by_id(client, auth_users, sample_posts):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.get(f"/posts/{sample_posts[0]["id"]}")
    
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == sample_posts[0]["id"]

# react_to_post
# 401
def test_react_to_post_route_unauthenticated(client):
    assert client.put("/posts/999999/reaction", json={"value": "like"}).status_code == 401

# 422
def test_react_to_post_invalid_value(client, auth_users, sample_posts):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.put(f"/posts/{sample_posts[0]["id"]}/reaction", json={"value": "love"})
    
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][1] == "value"
    assert response.json()["detail"][0]["msg"] == "Input should be 'like' or 'dislike'"

# 404
def test_react_to_post_invalid_post_id(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.put("/posts/99999999/reaction", json={"value": "like"})
    
    assert response.status_code == 404
    assert response.json()["detail"] == "Post not found"

# 403
def test_react_to_post_own_post(client, auth_users, sample_posts):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.put(f"/posts/{sample_posts[0]["id"]}/reaction", json={"value": "like"})
    
    assert response.status_code == 403
    assert response.json()["detail"] == "You cannot react to your own post"
    
# 409
def test_react_to_post_expired_post(client, auth_users, sample_posts, fake_clock):
    fake_clock.change_now(fake_clock.now + timedelta(minutes=20))
    
    client.headers["Authorization"] = f"Bearer {auth_users["Nick"]["token"]}"
    response = client.put(f"/posts/{sample_posts[0]["id"]}/reaction", json={"value": "like"})
    
    assert response.status_code == 409
    assert response.json()["detail"] == "You cannot react to an expired post"

# 200
def test_react_to_post_successful(client, auth_users, sample_posts):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    
    previous_post_likes = client.get(f"/posts/{sample_posts[1]["id"]}").json()["likes"]
    
    response = client.put(f"/posts/{sample_posts[1]["id"]}/reaction", json={"value": "like"})
    
    assert response.status_code == 200
    body =  response.json()
    assert body["id"] == sample_posts[1]["id"]
    assert body["likes"] == previous_post_likes + 1

def test_react_to_post_with_same_reaction(client, auth_users, sample_posts):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    client.put(f"/posts/{sample_posts[1]["id"]}/reaction", json={"value": "like"})
    
    previous_post_likes = client.get(f"/posts/{sample_posts[1]["id"]}").json()["likes"]
    
    response = client.put(f"/posts/{sample_posts[1]["id"]}/reaction", json={"value": "like"})
    
    assert response.status_code == 200
    body =  response.json()
    assert body["id"] == sample_posts[1]["id"]
    assert body["likes"] == previous_post_likes

def test_react_to_post_with_different_reaction(client, auth_users, sample_posts):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    client.put(f"/posts/{sample_posts[1]["id"]}/reaction", json={"value": "like"})
    
    previous_post_likes = client.get(f"/posts/{sample_posts[1]["id"]}").json()["likes"]
    previous_post_dislikes = client.get(f"/posts/{sample_posts[1]["id"]}").json()["dislikes"]
    
    response = client.put(f"/posts/{sample_posts[1]["id"]}/reaction", json={"value": "dislike"})
    
    assert response.status_code == 200
    body =  response.json()
    assert body["id"] == sample_posts[1]["id"]
    print(body)
    assert body["likes"] == previous_post_likes - 1
    assert body["dislikes"] == previous_post_dislikes + 1

# create_comment
# 401
def test_create_comment_route_unauthenticated(client):
    assert client.post("/posts/999999/comments", json=COMMENT).status_code == 401

# 422
def test_create_comment_invalid_body(client, auth_users, sample_posts):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.post(f"/posts/{sample_posts[0]["id"]}/comments", json={**COMMENT, "body":""})
    
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][1] == "body"
    assert response.json()["detail"][0]["msg"] == "String should have at least 1 character"

# 404
def test_create_comment_post_not_found(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.post("/posts/999999999/comments", json=COMMENT)
    
    assert response.status_code == 404

# 409
def test_create_comment_expired_post(client, auth_users, sample_posts, fake_clock):
    fake_clock.change_now(fake_clock.now + timedelta(minutes=20))
    
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.post(f"/posts/{sample_posts[0]["id"]}/comments", json=COMMENT)
    
    assert response.status_code == 409
    assert response.json()["detail"] == "You cannot comment on an expired post"
    
# 201
def test_create_comment_successful(client, auth_users, sample_posts):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.post(f"/posts/{sample_posts[0]["id"]}/comments", json=COMMENT)
    
    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["body"] == COMMENT["body"]
    assert body["user_id"] == sample_posts[0]["user_id"]
    assert body["post_id"] == sample_posts[0]["id"]
    assert isinstance(body["created_at"], str)

# TC04
def test_create_tech_post_TC04(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    response = client.post("/posts", json=POST)
    
    assert response.status_code == 201
    body = response.json()
    print(body)
    assert isinstance(body["id"], int)
    assert body["user_id"] == auth_users["Olga"]["user_id"]
    
# TC05
def test_create_tech_post_TC05(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    client.post("/posts", json=POST)
    
    client.headers["Authorization"] = f"Bearer {auth_users["Nick"]["token"]}"
    response = client.post("/posts", json=POST)
    
    assert response.status_code == 201
    body = response.json()
    print(body)
    assert isinstance(body["id"], int)
    assert body["user_id"] == auth_users["Nick"]["user_id"]
    
# TC06
def test_create_tech_post_TC06(client, auth_users):
    client.headers["Authorization"] = f"Bearer {auth_users["Olga"]["token"]}"
    client.post("/posts", json=POST)
    
    client.headers["Authorization"] = f"Bearer {auth_users["Nick"]["token"]}"
    client.post("/posts", json=POST)
    
    client.headers["Authorization"] = f"Bearer {auth_users["Mary"]["token"]}"
    response = client.post("/posts", json=POST)
    
    assert response.status_code == 201
    body = response.json()
    print(body)
    assert isinstance(body["id"], int)
    assert body["user_id"] == auth_users["Mary"]["user_id"]
    
# TC07
@pytest.mark.usefixtures("user_posts")
def test_get_posts_by_tech_topic_TC07(client):
    response = client.get("/posts?topic=Tech")
    
    assert response.status_code == 200
    posts = response.json()
    assert len(posts) == 3
    for post in posts:
        assert post["likes"] == 0
        assert post["dislikes"] == 0
        assert post["comments"] == []

# TC08
def test_likes_on_a_post_TC08(client, post_likes):
    mary_post_id = post_likes["Mary"]["post_id"]
    
    client.headers["Authorization"] = f"Bearer {post_likes["Nick"]["token"]}"
    
    assert client.get(f"/posts/{mary_post_id}").json()["likes"] == 2

# TC09
def test_likes_and_dislikes_on_posts_TC09(client, post_dislikes):
    nicks_post_id = post_dislikes["Nick"]["post_id"]
    mary_post_id = post_dislikes["Mary"]["post_id"]
    
    client.headers["Authorization"] = f"Bearer {post_dislikes["Nestor"]["token"]}"
    
    assert client.get(f"/posts/{nicks_post_id}").json()["likes"] == 1
    assert client.get(f"/posts/{mary_post_id}").json()["dislikes"] == 1

# TC10
def test_count_reactions_of_posts_TC10(client, post_dislikes):
    nicks_post_id = post_dislikes["Nick"]["post_id"]
    mary_post_id = post_dislikes["Mary"]["post_id"]
    client.headers["Authorization"] = f"Bearer {post_dislikes["Nestor"]["token"]}"
    
    # Mary's posts
    response = client.get(f"/posts/{mary_post_id}").json()
    assert response["likes"] == 2
    assert response["dislikes"] == 1
    
    # Nick's post
    response = client.get(f"/posts/{nicks_post_id}").json()
    assert response["likes"] == 1
    
# TC11
def test_user_likes_own_post_TC11(client, post_dislikes):
    mary_post_id = post_dislikes["Mary"]["post_id"]
    
    client.headers["Authorization"] = f"Bearer {post_dislikes["Mary"]["token"]}"
    response = client.put(f"/posts/{mary_post_id}/reaction", json={"value": "like"})
    
    assert response.status_code == 403
    
    response = client.get(f"/posts/{mary_post_id}").json()
    assert response["likes"] == 2

# TC12
def test_users_add_comments_to_post_TC12(client, post_comments):
    mary_post_id = post_comments["Mary"]["post_id"]
    
    client.headers["Authorization"] = f"Bearer {post_comments["Mary"]["token"]}"
    response = client.get(f"/posts/{mary_post_id}").json()
    
    assert len(response["comments"]) == 4

# TC13
def test_browsing_reactions_and_comments_TC13(client, post_comments):
    client.headers["Authorization"] = f"Bearer {post_comments["Mary"]["token"]}"
    response = client.get(f"/posts")
    
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 3
    for post in body:
        if post["id"] == post_comments["Mary"]["post_id"]:
            assert post["likes"] == 2
            assert post["dislikes"] == 1
            assert len(post["comments"]) == 4
        elif post["id"] == post_comments["Nick"]["post_id"]:
            assert post["likes"] == 1
            assert post["dislikes"] == 0
            assert len(post["comments"]) == 0
        elif post["id"] == post_comments["Olga"]["post_id"]:
            assert post["likes"] == 0
            assert post["dislikes"] == 0
            assert len(post["comments"]) == 0
        else:
            raise "Unexpected post found when browsing posts"

# TC14
def test_create_a_health_post_TC14(client, post_comments):
    client.headers["Authorization"] = f"Bearer {post_comments["Nestor"]["token"]}"
    response = client.post("/posts", json=HEALTH_POST)
    
    assert response.status_code == 201
    body = response.json()
    print(body)
    assert isinstance(body["id"], int)
    assert body["user_id"] == post_comments["Nestor"]["user_id"]

# TC15
def test_browse_health_posts_TC15(client, seeded_posts_plus_health):
    client.headers["Authorization"] = f"Bearer {seeded_posts_plus_health["Olga"]["token"]}"
    response = client.get("/posts?topic=Health")
    
    assert response.status_code == 200
    posts = response.json()
    assert len(posts) == 1
    assert posts[0]["id"] == seeded_posts_plus_health["Nestor"]["health_post_id"]

# TC16
def test_comment_on_live_health_post_TC16(client, seeded_posts_plus_health):
    nestors_health_post_id = seeded_posts_plus_health["Nestor"]["health_post_id"]
    client.headers["Authorization"] = f"Bearer {seeded_posts_plus_health["Mary"]["token"]}"
    response = client.post(f"/posts/{nestors_health_post_id}/comments", json=COMMENT)
    
    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["user_id"] == seeded_posts_plus_health["Mary"]["user_id"]

# TC17
def test_reaction_on_expired_post_TC17(client, fake_clock, all_seeded_posts):
    nestors_health_post_id = all_seeded_posts["Nestor"]["health_post_id"]
    client.headers["Authorization"] = f"Bearer {all_seeded_posts["Mary"]["token"]}"
    
    fake_clock.change_now(fake_clock.now + timedelta(minutes=20))
    response = client.put(f"/posts/{nestors_health_post_id}/reaction", json={"value": "like"})
    
    assert response.status_code == 409
    assert client.get(f"/posts/{nestors_health_post_id}").json()["likes"] == 0
    
# TC18
def test_expired_post_readable_TC18(client, fake_clock, all_seeded_posts):
    nestors_health_post_id = all_seeded_posts["Nestor"]["health_post_id"]
    client.headers["Authorization"] = f"Bearer {all_seeded_posts["Mary"]["token"]}"
    
    fake_clock.change_now(fake_clock.now + timedelta(minutes=20))
    response = client.get(f"/posts/{nestors_health_post_id}")
    
    assert response.status_code == 200
    assert len(response.json()["comments"]) == 1
    
# TC19
def test_expired_post_browsing_TC19(client, fake_clock, all_seeded_posts):
    nestors_health_post_id = all_seeded_posts["Nestor"]["health_post_id"]
    client.headers["Authorization"] = f"Bearer {all_seeded_posts["Mary"]["token"]}"
    
    fake_clock.change_now(fake_clock.now + timedelta(minutes=20))
    response = client.get("/posts?topic=Sport&status=Expired")
    
    assert response.status_code == 200
    assert len(response.json()) == 0