import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from ai.vectorstore import get_client, get_collection
from ai.llm import get_llm
from routers.ws_classify import router as ws_router
from routers.token import router as token_router 
from routers.ai_memory import router as memory_router
from auth.router import router as auth_router

load_dotenv()

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
LK_API_KEY = os.getenv("LIVEKIT_API_KEY")
LK_API_SECRET = os.getenv("LIVEKIT_API_SECRET")
LK_SERVER_URL = os.getenv("LIVEKIT_URL")

ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8000",
    "https://maskkingsrbija.com",
    "https://www.maskkingsrbija.com",
    "https://mirror-ai-frontend.vercel.app",
    # Ako koristiš preview buildove:
    # "https://*.vercel.app",
]

if not (LK_API_KEY and LK_API_SECRET and LK_SERVER_URL):
    raise RuntimeError("Missing LIVEKIT_* env vars in .env")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # STARTUP
    client = get_client()
    app.state.client = client
    app.state.collection = get_collection(client)
    app.state.llm = get_llm()
    print("✅ LLM & Weaviate inicijalizovani")

    try:
        yield
    finally:
        # SHUTDOWN
        try:
            app.state.client.close()
            print("🛑 Weaviate konekcija zatvorena")
        except Exception:
            pass

app = FastAPI(lifespan=lifespan)


app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# registruješ dodatne rutere
app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(ws_router)
app.include_router(token_router) 
app.include_router(memory_router)

@app.get("/")
def index():
    return {"status": "OK", "message": "Server radi"}
