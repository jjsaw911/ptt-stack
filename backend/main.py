import importlib
import os
from typing import List

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from livekit import api as lk_api

# Optional: OpenAI client for chatbot
_openai_spec = importlib.util.find_spec("openai")
if _openai_spec:
    from openai import OpenAI  # new OpenAI client
else:
    OpenAI = None  # type: ignore


app = FastAPI()

# Allow your frontend / apps to talk to this backend
origins = [
    "https://www.docuwhisper.com",
    "https://ptt.docuwhisper.com",
    "http://localhost:3000",
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TokenRequest(BaseModel):
    room: str
    identity: str


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]


# --- LiveKit token helpers ----------------------------------------------------


def _build_token(room: str, identity: str) -> str:
    """
    Build a LiveKit access token using env LIVEKIT_API_KEY / LIVEKIT_API_SECRET
    (set in docker-compose.yml).
    """
    # AccessToken() will read LIVEKIT_API_KEY / LIVEKIT_API_SECRET from env
    token = (
        lk_api.AccessToken()
        .with_identity(identity)
        .with_grants(
            lk_api.VideoGrants(
                room_join=True,
                room=room,
            )
        )
        .to_jwt()
    )
    return token


@app.get("/health")
def health():
    return {"status": "ok"}


# POST variant (JSON body)
@app.post("/token")
def create_token_post(data: TokenRequest):
    token = _build_token(data.room, data.identity)
    return {"token": token}


# GET variant (query params) – used by mobile / web clients
@app.get("/token")
def create_token_get(
    room: str = Query(...),
    identity: str = Query(...),
):
    token = _build_token(room, identity)
    return {"token": token}


# --- Chatbot endpoint (safe if OPENAI_API_KEY is missing) ---------------------


OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

openai_client = None
if OpenAI is not None and OPENAI_API_KEY:
    try:
        openai_client = OpenAI(api_key=OPENAI_API_KEY)
    except Exception:
        # Don't crash the app if the key is wrong; chatbot will just 500/503.
        openai_client = None


@app.post("/api/chatbot")
async def chatbot(req: ChatRequest):
    """
    Simple chatbot endpoint used by the floating PTT widget on your marketing site.

    Expects: { "messages": [ { "role": "user" | "assistant", "content": "..." }, ... ] }
    Returns: { "reply": "..." }
    """
    if openai_client is None:
        # Backend still runs and /token works even if the bot isn't configured
        raise HTTPException(
            status_code=503,
            detail="Chatbot is not configured (missing or invalid OPENAI_API_KEY).",
        )

    try:
        # Adjust model name if you prefer a different one
        completion = openai_client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": m.role, "content": m.content} for m in req.messages],
            max_tokens=400,
        )
        reply = completion.choices[0].message.content or ""
        return {"reply": reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chatbot error: {e}")
