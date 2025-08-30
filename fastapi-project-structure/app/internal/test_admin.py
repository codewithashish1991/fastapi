from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

valid_headers = {"X-token": "fake-super-secret-token"}


def test_admin_with_valid_token():
    response = client.post("/admin/?token=jessica", headers=valid_headers)
    assert response.status_code == 200

def test_admin_with_invalid_token():
    response = client.post("/admin/?token=jessica", headers={"X-Token": "wrong"})
    assert response.status_code == 400