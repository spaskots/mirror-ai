# routers/token.py
import os, uuid, datetime
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from dotenv import load_dotenv

# samo ovo iz 'livekit.api' – bez RoomServiceClient/LiveKitAPI
from livekit.api import AccessToken, VideoGrants
from auth.security import get_current_user
from auth.models import User

load_dotenv()

LK_API_KEY = os.getenv("LIVEKIT_API_KEY")
LK_API_SECRET = os.getenv("LIVEKIT_API_SECRET")
LK_SERVER_URL = os.getenv("LIVEKIT_URL")
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")

if not (LK_API_KEY and LK_API_SECRET and LK_SERVER_URL):
    raise RuntimeError("Missing LIVEKIT_* env vars in .env")

router = APIRouter(prefix="", tags=["token"])

class TokenReq(BaseModel):
    roomName: str
    identity: str | None = None
    name: str | None = None

class TokenResp(BaseModel):
    token: str
    serverUrl: str

@router.post("/token", response_model=TokenResp)
def create_token(
    req: TokenReq,
    user: User = Depends(get_current_user),   # 🔒 OVO GA ZAKLJUČAVA
):
    # IDENTITET JE UVEK EMAIL USERA
    identity = user.email
    
    # name možeš da držiš odvojeno, ali realno isto ti je email
    name = req.name or user.email

    try:
        grants = VideoGrants(
            room_join=True,
            room=req.roomName,
            can_publish=True,
            can_subscribe=True,
            can_publish_data=True,
        )
        at = (
            AccessToken()                      # key/secret čita iz env-a
            .with_identity(identity)
            .with_name(name)
            .with_grants(grants)
            .with_ttl(datetime.timedelta(hours=1))
        )
        jwt = at.to_jwt()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Token error: {e}")

    return TokenResp(token=jwt, serverUrl=LK_SERVER_URL)

@router.post("/dg-token")
def dg_token():
    return {"token": DEEPGRAM_API_KEY}
