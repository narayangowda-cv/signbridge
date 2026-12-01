import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "db_mode" in data

def test_auth_login_demo():
    response = client.post("/auth/login", data={"username": "demo@signbridge.ai", "password": "Demo@1234"})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["role"] == "user"

def test_auth_login_admin():
    response = client.post("/auth/login", data={"username": "admin@signbridge.ai", "password": "Admin@1234"})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["role"] == "admin"

def test_vocabulary_endpoint():
    response = client.get("/vocabulary")
    assert response.status_code == 200
    data = response.json()
    assert "supported_classes" in data
    assert "phrases" in data
    assert len(data["phrases"]) > 0

def test_phrase_matching():
    response = client.post("/match-phrase", json={"query": "i need water"})
    assert response.status_code == 200
    data = response.json()
    assert data["matched"] is True
    assert data["result"]["id"] == "water"

def test_phrase_matching_unmatched():
    response = client.post("/match-phrase", json={"query": "quantum computing astrophysics"})
    assert response.status_code == 200
    data = response.json()
    assert data["matched"] is False
    assert "not currently available" in data["message"]

def test_predict_gesture_valid():
    # 21 landmarks of dummy x,y,z coordinates
    dummy_landmarks = [{"x": float(i)/21, "y": float(i)/42, "z": 0.1} for i in range(21)]
    response = client.post("/predict-gesture", json={"landmarks": dummy_landmarks, "confidence_threshold": 0.5})
    assert response.status_code == 200
    data = response.json()
    assert "prediction" in data
    assert "confidence" in data

def test_rbac_phrase_upsert_unauthorized():
    # Regular user attempting to add/update phrase should get 403
    login_res = client.post("/auth/login", data={"username": "demo@signbridge.ai", "password": "Demo@1234"})
    token = login_res.json()["access_token"]
    
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "id": "test_phrase",
        "display_text": "Test Phrase",
        "video": "test.mp4",
        "synonyms": ["test"],
        "supported": True,
        "category": "general"
    }
    response = client.post("/vocabulary/phrase", json=payload, headers=headers)
    assert response.status_code == 403

def test_rbac_phrase_upsert_authorized_admin():
    login_res = client.post("/auth/login", data={"username": "admin@signbridge.ai", "password": "Admin@1234"})
    token = login_res.json()["access_token"]
    
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "id": "admin_test",
        "display_text": "Admin Test",
        "video": "admin.mp4",
        "synonyms": ["admintest"],
        "supported": True,
        "category": "general"
    }
    response = client.post("/vocabulary/phrase", json=payload, headers=headers)
    assert response.status_code == 200
    assert response.json()["status"] == "success"

def test_conversation_history_flow():
    login_res = client.post("/auth/login", data={"username": "demo@signbridge.ai", "password": "Demo@1234"})
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Add history
    log_payload = {
        "direction": "sign_to_text",
        "input_data": "hello",
        "output_text": "Hello",
        "confidence": 0.95
    }
    add_res = client.post("/history", json=log_payload, headers=headers)
    assert add_res.status_code == 200
    
    # Get history
    get_res = client.get("/history", headers=headers)
    assert get_res.status_code == 200
    assert len(get_res.json()["history"]) > 0
    
    # Clear history
    del_res = client.delete("/history", headers=headers)
    assert del_res.status_code == 200
