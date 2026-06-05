# routers/classify.py
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from services.classifier_service import ClassifierService

router = APIRouter(prefix="/classify", tags=["ml"])

service = ClassifierService()  # singleton modele dobija iz registry-ja

# ---- SCHEMAS ----

class ClassifyRequest(BaseModel):
    # Browser već šalje NORMALIZOVAN i KVANTIZOVAN vektor
    face: Optional[List[float]] = Field(default=None, description="Preprocessed face vector")
    pose: Optional[List[float]] = None
    left_hand: Optional[List[float]] = None
    right_hand: Optional[List[float]] = None

    # meta (opciono)
    session_id: Optional[str] = None
    ts_ms: Optional[int] = None

class OneResult(BaseModel):
    class_id: int
    label: str
    score: float | None = None  # ako želiš iz modela (argmax prob), inače None

class ClassifyResponse(BaseModel):
    face: Optional[OneResult] = None
    pose: Optional[OneResult] = None
    left_hand: Optional[OneResult] = None
    right_hand: Optional[OneResult] = None


@router.post("/", response_model=ClassifyResponse)
def classify(req: ClassifyRequest):
    if not any([req.face, req.pose, req.left_hand, req.right_hand]):
        raise HTTPException(status_code=400, detail="No vectors provided.")

    out: Dict[str, Any] = {}

    if req.face:
        cid, label, score = service.classify_face(req.face)
        out["face"] = OneResult(class_id=cid, label=label, score=score)

    if req.pose:
        cid, label, score = service.classify_pose(req.pose)
        out["pose"] = OneResult(class_id=cid, label=label, score=score)

    if req.left_hand:
        cid, label, score = service.classify_hand(req.left_hand)
        out["left_hand"] = OneResult(class_id=cid, label=label, score=score)

    if req.right_hand:
        cid, label, score = service.classify_hand(req.right_hand)
        out["right_hand"] = OneResult(class_id=cid, label=label, score=score)

    return ClassifyResponse(**out)
