from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

valid_headers = {"X-token": "fake-super-secret-token"}


def test_read_items():
    res = client.get("/items/?token=jessica", headers=valid_headers)
    assert res.status_code == 200
    assert "plumbs" in res.json()

def test_get_existing_item():
    res = client.get("/items/plumbs?token=jessica", headers=valid_headers)
    assert res.status_code == 200
    assert res.json() == {"name": "plumbs"}

def test_get_non_existing_item():
    res = client.get("/items/invalid?token=jessica", headers=valid_headers)
    assert res.status_code == 404
    assert res.json() == {'detail': 'item not found'}

def test_update_valid_item():
    res = client.put("/items/plumbs?token=jessica", headers=valid_headers)
    assert res.status_code == 200
    assert res.json() == {'item_id': 'plumbs', 'name': 'The great Plumbus'}

def test_update_invalid_item():
    res = client.put("/items/gun?token=jessica", headers=valid_headers)
    assert res.status_code == 400
    assert res.json() == {'detail': 'you can only update plumbs item'}

