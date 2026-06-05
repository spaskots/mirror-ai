# backend/routers/memory_routes.py
from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel
from typing import List

from ai.vectorstore import get_client, get_collection
from ai.memory import add_episodic_memory, episodic_system_prompt
from ai.prompts import reflection_prompt
from ai.llm import get_llm
from utils.ai_parser import safe_json_parse
from utils.ai_helpers import _extract_current_state, _compute_trend
from weaviate.classes.query import Filter

router = APIRouter(
    prefix="/memory",
    tags=["memory"],
)


def deps(request: Request):
    # čita već inicijalizovane objekte iz app.state
    try:
        return (
            request.app.state.client,
            request.app.state.collection,
            request.app.state.llm,
        )
    except AttributeError:
        # ako nisi setovao u lifespan-u, ovde ćeš završiti
        raise HTTPException(
            status_code=500,
            detail="Memory deps nisu inicijalizovani na app.state (client/collection/llm).",
        )


class Turn(BaseModel):
    speaker: str
    speech: str
    body_language: str | None = None


class IngestReq(BaseModel):
    session_id: str
    turns: List[Turn]


class AnalyzeReq(BaseModel):
    session_id: str
    limit: int = 3


@router.post("/ingest")
def ingest(req: IngestReq, request: Request):
    # ✅ PROSLEDI request
    _, collection, _ = deps(request)

    messages = [t.model_dump() for t in req.turns]
    add_episodic_memory(collection, messages, session_id=req.session_id)

    return {"ok": True}


@router.post("/analyze2")
def analyze(req: AnalyzeReq, request: Request):
    # ✅ PROSLEDI request
    _, collection, llm = deps(request)

    # ovo vraća SystemMessage
    sys_msg = episodic_system_prompt(collection, "analysis", req.session_id)

    # reflection_prompt.format očekuje string
    raw = llm.invoke(
        reflection_prompt.format(conversation=sys_msg.content)
    ).content

    # PARSIRAJ JSON sigurno
    # analysis = safe_json_parse(raw)

    return {
        "conversation": sys_msg.content,
        "analysis": raw,
    }

@router.post("/analyze")
def analyze(req: AnalyzeReq, request: Request):
    """
    Vraća:
      - current_state: stanje iz NAJNOVIJE epizode
      - trend: poređenje prve i poslednje (u okviru poslednjih N)
      - qualitative_shift: razlike u emocijama/wants
      - overall_direction: 'improving' / 'worsening' / 'mixed'
    """
    _, collection, _ = deps(request)

    # 1) Uzmi više epizoda za session_id (npr. do 50), pa lokalno sortiraj
    res = collection.query.fetch_objects(
        filters=Filter.by_property("session_id").equal(req.session_id),
        limit=50,  # safety cap
    )

    if not res.objects:
        raise HTTPException(status_code=404, detail="No memory found for this session_id")

    # sortiraj po timestamp-u rastuće: najstariji -> najnoviji
    objs = sorted(
        res.objects,
        key=lambda o: o.properties.get("timestamp", 0) or 0
    )

    # uzmi samo poslednjih N epizoda za trend
    if len(objs) > req.limit:
        objs = objs[-req.limit:]

    # NAJNOVIJA epizoda = poslednji objekat
    latest = objs[-1].properties

    current_state = _extract_current_state(latest)
    trend_data = _compute_trend(objs)

    return {
        "session_id": req.session_id,
        "episodes_used": len(objs),
        "current_state": current_state,
        "trend": trend_data["numeric_trend"],
        "qualitative_shift": trend_data["qualitative_shift"],
        "overall_direction": trend_data["overall_direction"],
    }

@router.get("/ping")
def ping():
    return {"status": "memory router OK"}
