from fastapi import FastAPI
from src.models import Item


app = FastAPI()


@app.get("/health")
def health():
    return "Ok"

@app.get("/")
def hello():
    return {"response": "Ok"}

@app.get("/items/{item_id}")
def get_item(item_id: int):
    print("item_id", item_id)
    return {"response": "Ok", "item_id": item_id, "item": {"id": item_id}}

@app.post("/items")
def add_items(item: Item):
    # Adding to db
    print(f"reading item: {item}")
    return {"response": "Ok", "item": item}

@app.put("/items/{item_id}")
def update_item(item_id: int, item: Item):
    # Update to db
    print(f"reading item in put request: {item}")
    return {"response": "Ok", "action": "update", "item": item}     
