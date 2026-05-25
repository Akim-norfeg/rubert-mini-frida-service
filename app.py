import time

from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sergeyzh/rubert-mini-frida"

app = FastAPI()

model = SentenceTransformer(MODEL_NAME)


class EmbedRequest(BaseModel):
    text: str


@app.get("/")
def root():
    return {
        "message": "rubert-mini-frida inference service",
        "endpoints": {
            "health": "GET /health",
            "embed": "POST /embed",
        },
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/embed")
def embed(request: EmbedRequest):
    start_time = time.time()

    embedding = model.encode(request.text)

    inference_time_ms = (time.time() - start_time) * 1000

    return {
        "embedding": embedding.tolist(),
        "inference_time_ms": inference_time_ms,
        "embedding_size": len(embedding),
    }