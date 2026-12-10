from contextlib import asynccontextmanager

from fastapi import FastAPI
from presidio_anonymizer import AnonymizerEngine

from transformers import pipeline

from app.pii import build_analyzer

MODEL_ID = "StanfordAIMI/stanford-deidentifier-base"

@asynccontextmanager
async def lifespan(app: FastAPI)-> pipeline:
    # Runs once at startup
    app.state.standford_ner = pipeline(
        "token-classification",
        model=MODEL_ID,
        aggregation_strategy="simple"
    )
    # General-purpose PII (Presidio + spaCy)
    app.state.pii_analyzer = build_analyzer()
    app.state.pii_anonymizer = AnonymizerEngine()
    yield

    del app.state.standford_ner
    del app.state.pii_analyzer
    del app.state.pii_anonymizer
    
    