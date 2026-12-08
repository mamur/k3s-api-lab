import os
import time
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import sessionmaker, declarative_base, Session

app = FastAPI(title="K3s DevOps Lab API + MySQL")

ENV_NAME = os.getenv("APP_ENV", "development")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./test.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ItemModel(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0)

class ItemCreate(BaseModel):
    name: str
    price: float
    stock: int = 1

for _ in range(15):
    try:
        Base.metadata.create_all(bind=engine)
        with SessionLocal() as db:
            if db.query(ItemModel).count() == 0:
                db.add_all([
                    ItemModel(id=1, name="Router Mikrotik", price=850000, stock=10),
                    ItemModel(id=2, name="Switch Cisco", price=2500000, stock=5),
                ])
                db.commit()
        break
    except Exception:
        time.sleep(2)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def health_check():
    db_type = "mysql" if "mysql" in DATABASE_URL else "sqlite"
    return {"status": "healthy", "environment": ENV_NAME, "database": db_type}

@app.get("/items")
def list_items(db: Session = Depends(get_db)):
    return db.query(ItemModel).all()

@app.post("/items", status_code=201)
def create_item(item: ItemCreate, db: Session = Depends(get_db)):
    new_item = ItemModel(name=item.name, price=item.price, stock=item.stock)
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item

@app.get("/items/{item_id}")
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(ItemModel).filter(ItemModel.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    return item

@app.post("/items/{item_id}/discount")
def calculate_discount(item_id: int, discount_percent: float, db: Session = Depends(get_db)):
    if discount_percent < 0 or discount_percent > 100:
        raise HTTPException(status_code=400, detail="Invalid discount percent")
    item = db.query(ItemModel).filter(ItemModel.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    final_price = item.price - (item.price * (discount_percent / 100))
    return {"id": item.id, "name": item.name, "final_price": final_price}
