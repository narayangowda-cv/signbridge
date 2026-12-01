from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_health_and_seeded_55_signs():
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert len(data["supported_classes"]) >= 55


def test_single_hand_and_two_hand_predict():
    one_hand = [{"x": 0.5, "y": 0.5, "z": 0.0} for _ in range(21)]
    res1 = client.post("/predict-gesture", json={"landmarks": one_hand})
    assert res1.status_code == 200

    two_hands = [one_hand, one_hand]
    res2 = client.post("/predict-gesture", json={"landmarks": two_hands})
    assert res2.status_code == 200


def test_phrase_matching_for_avatar():
    res = client.post("/match-phrase", json={"query": "hello"})
    assert res.status_code == 200


def test_admin_auth_flow():
    client.post(
        "/auth/register",
        json={"email": "testadmin@signbridge.ai", "password": "AdminPassword123!", "role": "admin"},
    )
    login = client.post(
        "/auth/login",
        data={"username": "testadmin@signbridge.ai", "password": "AdminPassword123!"},
    )
    assert login.status_code == 200
    assert "access_token" in login.json()
