from fastapi import FastAPI, Request
from transformers import pipeline
from app.inference import lifespan
from app.models import DeidentifyModel, Item, PiiDeidentifyResponse, PiiEntity
from app.pii import deidentify
from api.routes.health import health as health_routes


app = FastAPI(title="De-identification API", lifespan=lifespan)


app.include_router(health_routes)


# @app.get("/health")
# def health():
#     return "Ok"

# @app.get("/")
# def hello():
#     return {"response": "Ok"}

# @app.get("/items/{item_id}")
# def get_item(item_id: int):
#     print("item_id", item_id)
#     return {"response": "Ok", "item_id": item_id, "item": {"id": item_id}}

# @app.post("/items")
# def add_items(item: Item):
#     # Adding to db
#     print(f"reading item: {item}")
#     return {"response": "Ok", "item": item}

# @app.put("/items/{item_id}")
# def update_item(item_id: int, item: Item):
#     # Update to db
#     print(f"reading item in put request: {item}")
#     return {"response": "Ok", "action": "update", "item": item}     

# @app.post("/deidentify")
# def de_identify_item(deidentify_item: DeidentifyModel, request: Request):
#     ner: pipeline = request.app.state.standford_ner 
#     results = ner(deidentify_item.text, stride=64)
    
#     loop_results = [{**r, "score": float(r["score"])} for r in results]

#     print("-----------------Printing results-----------------------------")
#     for item in loop_results:
#         print(f"item: {item}")

#     return {"entities": loop_results}


# @app.post("/pii/deidentify", response_model=PiiDeidentifyResponse)
# def deidentify_pii(body: DeidentifyModel, request: Request):
#     text, results = deidentify(
#         request.app.state.pii_analyzer, request.app.state.pii_anonymizer, body.text
#     )
#     entities = [
#         PiiEntity(type=r.entity_type, start=r.start, end=r.end, score=r.score)
#         for r in results
#     ]
#     return PiiDeidentifyResponse(text=text, entities=entities)
    