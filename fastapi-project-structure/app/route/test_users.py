from fastapi.testclient import TestClient
from app.main import app  # main app that includes users router

client = TestClient(app)

def test_read_users_default():
    response = client.get("/users/?token=jessica")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 3
    assert data[0] == {"username": "wtit768"}

def test_read_users_with_limit():
    response = client.get("/users/?token=jessica&limit=1")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["username"] == "wtit768"

def test_read_users_with_offset_and_limit():
    response = client.get("/users/?offset=1&limit=2&token=jessica&")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["username"] == "dp1991"
    assert data[1]["username"] == "moneynath"

def test_read_user_me():
    response = client.get("/users/me?token=jessica&")
    assert response.status_code == 200
    data = response.json()
    assert data == {"username": "dp1991"}

def test_read_user_by_username():
    response = client.get("/users/wtit768?token=jessica&")
    assert response.status_code == 200
    data = response.json()
    assert data == {"username": "wtit768"}

def test_read_user_with_special_username():
    response = client.get("/users/some-user123?token=jessica&")
    assert response.status_code == 200
    data = response.json()
    assert data == {"username": "some-user123"}