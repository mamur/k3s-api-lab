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

def test_calculate_discount():
    response = client.post("/items/1/discount?discount_percent=10")
    assert response.status_code == 200
    assert response.json()["final_price"] == 765000.0

def test_discount_invalid_percent():
    # Test negative discount
    response_neg = client.post("/items/1/discount?discount_percent=-5")
    assert response_neg.status_code == 400
    assert response_neg.json()["detail"] == "Invalid discount percent"

    # Test discount greater than 100
    response_over = client.post("/items/1/discount?discount_percent=150")
    assert response_over.status_code == 400
    assert response_over.json()["detail"] == "Invalid discount percent"
