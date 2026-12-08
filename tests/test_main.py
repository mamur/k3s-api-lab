from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    res = client.get("/")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

def test_create_and_list_item():
    res = client.post("/items", json={"name": "Access Point UniFi", "price": 1500000, "stock": 4})
    assert res.status_code == 201
    assert res.json()["name"] == "Access Point UniFi"

def test_calculate_discount():
    res = client.post("/items/1/discount?discount_percent=10")
    assert res.status_code == 200
    assert res.json()["final_price"] == 765000.0

def test_invalid_discount():
    res = client.post("/items/1/discount?discount_percent=150")
    assert res.status_code == 400
