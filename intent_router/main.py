"""FastAPI app exposing the intent classification + action routing pipeline.

Run with:
    uvicorn intent_router.main:app --reload
"""

from fastapi import FastAPI
from pydantic import BaseModel

from intent_router.router import ActionRouter
from intent_router.schemas import RouteResult

app = FastAPI(title="Customer Intent Router")
_router = ActionRouter()


class ClassifyRequest(BaseModel):
    message: str


@app.post("/classify", response_model=RouteResult)
def classify(request: ClassifyRequest) -> RouteResult:
    return _router.route(request.message)


@app.get("/health")
def health():
    return {"status": "ok"}
