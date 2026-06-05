# routers/ws_classify.py
from typing import Any, Dict, Optional, List
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from pydantic import BaseModel
from services.classifier_service import ClassifierService

router = APIRouter(prefix="/ws", tags=["ml"])
service = ClassifierService()  # singleton modeli u memoriji procesa

class WSIn(BaseModel):
    # opciono: meta
    session_id: Optional[str] = None
    # vektori (već normalizovani na FE)
    face: Optional[List[float]] = None
    pose: Optional[List[float]] = None
    left_hand: Optional[List[float]] = None
    right_hand: Optional[List[float]] = None

class WSOut(BaseModel):
    face: Optional[Dict[str, Any]] = None
    pose: Optional[Dict[str, Any]] = None
    left_hand: Optional[Dict[str, Any]] = None
    right_hand: Optional[Dict[str, Any]] = None

@router.websocket("/classify")
async def ws_classify(ws: WebSocket):
    # Ako želiš auth: očekuj ?token=... i verifikuj pre accept
    await ws.accept()
    try:
        while True:
            raw = await ws.receive_json()
            try:
                req = WSIn(**raw)
            except Exception as e:
                await ws.send_json({"error": f"bad_payload: {e}"})
                continue

            out: Dict[str, Any] = {}

            if req.face:
                cid, label, score = service.classify_face(req.face)
                out["face"] = {"class_id": cid, "label": label, "score": score}
            if req.pose:
                cid, label, score = service.classify_pose(req.pose)
                out["pose"] = {"class_id": cid, "label": label, "score": score}
            if req.left_hand:
                cid, label, score = service.classify_hand(req.left_hand)
                out["left_hand"] = {"class_id": cid, "label": label, "score": score}
            if req.right_hand:
                cid, label, score = service.classify_hand(req.right_hand)
                out["right_hand"] = {"class_id": cid, "label": label, "score": score}

            await ws.send_json(WSOut(**out).model_dump())
    except WebSocketDisconnect:
        pass
