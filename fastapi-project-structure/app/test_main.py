from fastapi.testclient import TestClient

from .main import app

client = TestClient(app)

def test_root():
    response = client.get("/?token=jessica")
    assert response.status_code == 200
    assert response.json() == {
        "message": "Hello Bigger Applications!"
    }

def test_root_bad_token():
    response = client.get("/?token=dfdfg")
    assert response.status_code == 400
    assert response.json() == {
        "detail": "No Jessica token provided"
    }

def test_root_no_token():
    response = client.get("/")
    assert response.status_code == 422
    assert response.json() == {'detail': [{'input': None, 'loc': ['query', 'token'], 'msg': 'Field required', 'type': 'missing'}]}

def test_root_token_case_sensitive():
    response = client.get("/?token=Jessica")  # uppercase J
    assert response.status_code == 400
    assert response.json() == {"detail": "No Jessica token provided"}

def test_root_extra_query_param():
    response = client.get("/?token=jessica&foo=bar")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello Bigger Applications!"}
