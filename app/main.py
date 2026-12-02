from contextlib import asynccontextmanager
import re
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator
from app.config import MAX_HISTORY_MESSAGES, HF_TOKEN, HF_MODEL
from app.memory import get_recent_messages, init_db, save_exchange
from app.model import ModelNotConfigured, ModelProviderError, generate_reply
from app.security import verify_app_key

@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield

app = FastAPI(title="YUI APEX API", version="0.2.0", lifespan=lifespan)

class ChatRequest(BaseModel):
    user_id: str = Field(default="demo", min_length=1, max_length=64)
    message: str = Field(min_length=1, max_length=6000)

    @field_validator("user_id")
    @classmethod
    def validate_user_id(cls, value: str) -> str:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
            raise ValueError("user_id may contain only letters, numbers, underscores and hyphens.")
        return value

@app.get("/")
def root():
    return {"name": "YUI APEX", "version": "0.2.0", "docs": "/docs", "health": "/health"}

@app.get("/health")
def health():
    return {"status": "ok", "project": "YUI APEX", "version": "0.2.0",
            "model_configured": bool(HF_TOKEN and HF_MODEL)}

@app.post("/chat", dependencies=[Depends(verify_app_key)])
async def chat(request: ChatRequest):
    history = get_recent_messages(request.user_id, MAX_HISTORY_MESSAGES)
    try:
        answer = await generate_reply(history, request.message)
    except ModelNotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ModelProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    save_exchange(request.user_id, request.message, answer)
    return {"assistant": "YUI", "reply": answer, "user_id": request.user_id}
