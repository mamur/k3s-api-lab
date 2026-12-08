from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_get_existing_item():
    response = client.get("/items/1")
    assert response.status_code == 200
    assert response.json()["name"] == "Router Mikrotik"

def test_create_and_list_item():
    res = client.post("/items", json={"name": "Access Point UniFi", "price": 1500000, "stock": 4})
    assert res.status_code == 201
    assert response.json()["name"] == "Access Point UniFi"

def test_calculate_discount():
    response = client.post("/items/1/discount?discount_percent=10")
    assert response.status_code == 200
    assert response.json()["final_price"] == 765000.0

def test_invalid_discount():
    response = client.post("/items/1/discount?discount_percent=150")
    assert response.status_code == 400
