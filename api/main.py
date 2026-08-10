from fastapi import FastAPI
from pydantic import BaseModel, Field

from core.config import APP_VERSION
from core.graph import run_newsgenie


app = FastAPI(title="NewsGenie API", version=APP_VERSION)


class ChatRequest(BaseModel):
    query: str = Field(min_length=2, max_length=2000)
    category: str = "general"
    conversation: list[dict[str, str]] = Field(default_factory=list)


@app.get("/")
def root():
    return {"status": "Running", "application": "NewsGenie", "version": APP_VERSION}


@app.get("/health")
def health():
    return {"status": "healthy", "application": "NewsGenie", "version": APP_VERSION}


@app.post("/v1/chat")
def chat(request: ChatRequest):
    return run_newsgenie(request.query, request.category, request.conversation)
