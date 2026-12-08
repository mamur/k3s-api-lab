import os
from fastapi import FastAPI, HTTPException

app = FastAPI(title="K3s DevOps Lab API")

ENV_NAME = os.getenv("APP_ENV", "development")

items_db = {
    1: {"name": "Router Mikrotik", "price": 850000, "stock": 10},
    2: {"name": "Switch Cisco", "price": 2500000, "stock": 5},
}

@app.get("/")
def health_check():
    return {"status": "healthy", "environment": ENV_NAME}

@app.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    return {"id": item_id, **items_db[item_id]}

@app.post("/items/{item_id}/discount")
def calculate_discount(item_id: int, discount_percent: float):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    
    # Validate discount percent
    if discount_percent < 0 or discount_percent > 100:
        raise HTTPException(status_code=400, detail="Invalid discount percent")
    
    price = items_db[item_id]["price"]
    final_price = price - (price * (discount_percent / 100))
    return {"id": item_id, "final_price": final_price}
