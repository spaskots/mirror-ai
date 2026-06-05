# -*- coding: utf-8 -*-
import json
import re
from typing import Any, Dict, List

def split_sentences(text: str) -> List[str]:
    if not text:
        return []
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]

def truncate(s: str, n: int = 600) -> str:
    return (s[:n] + "…") if s and len(s) > n else (s or "")

def format_conversation(msgs: List[Dict[str, Any]]) -> str:
    parts = []
    for m in msgs:
        speaker = m.get("speaker", "UNKNOWN").upper()
        speech = m.get("speech", "")
        body = m.get("body_language", "N/A")
        parts.append(f"{speaker}:\nSpeech: {speech}\nBody Language: {body}\n")
    return "\n---\n".join(parts)

def safe_reflection_json(raw: str) -> Dict[str, Any] | None:
    """
    Očekuje JSON sa ključevima (novi model):

    - conversation_summary: str
    - final_status: { emotion, energy, openness, stress }
    - wants / thinks / feels / hides / plans: list[str]
    - host_direction: list[str]
    - behavioral_evidence: list[dict]
    - recommended_next_step: str
    - model_confidence: float
    - context_tags: list[str]

    Ako nešto fali, dopunjava se podrazumevanim vrednostima.
    """

    obj = None

    # 1) prvo probaj da je ceo `raw` čist JSON
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError:
        # 2) fallback – izvuci od prve do poslednje vitičaste
        start = raw.find("{")
        end = raw.rfind("}")
        if start == -1 or end == -1 or end <= start:
            return None
        chunk = raw[start:end + 1]
        try:
            obj = json.loads(chunk)
        except json.JSONDecodeError:
            return None

    if not isinstance(obj, dict):
        return None

    # tekstualna polja (ako hoćeš da zadržiš what_worked/what_to_avoid za kasnije, može ovde)
    base_text_fields = [
        "conversation_summary",
        "recommended_next_step",
        "what_worked",
        "what_to_avoid",
    ]

    list_fields = [
        "wants",
        "thinks",
        "feels",
        "hides",
        "plans",
        "host_direction",
        "behavioral_evidence",
        "context_tags",
    ]

    for k in base_text_fields:
        obj.setdefault(k, "")

    for k in list_fields:
        val = obj.get(k, [])
        # osiguraj da je lista
        if not isinstance(val, list):
            val = [val] if val else []
        obj[k] = val

    # final_status – dict sa defaultima
    fs = obj.get("final_status") or {}
    if not isinstance(fs, dict):
        fs = {}

    fs.setdefault("emotion", "unknown")
    fs.setdefault("energy", 0.50)
    fs.setdefault("openness", 0.50)
    fs.setdefault("stress", 0.50)
    obj["final_status"] = fs

    # model_confidence – float
    mc = obj.get("model_confidence", 0.50)
    try:
        mc = float(mc)
    except (TypeError, ValueError):
        mc = 0.50
    obj["model_confidence"] = mc

    return obj
