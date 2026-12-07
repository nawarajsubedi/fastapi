from contextlib import asynccontextmanager

from fastapi import FastAPI

from transformers import pipeline

MODEL_ID = "StanfordAIMI/stanford-deidentifier-base"

@asynccontextmanager
async def lifespan(app: FastAPI)-> pipeline:
    # Runs once at startup
    app.state.standford_ner = pipeline(
        "token-classification",
        model=MODEL_ID,
        aggregation_strategy="simple"
    )
    yield

    del app.state.standford_ner
