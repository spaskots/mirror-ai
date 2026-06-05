# -*- coding: utf-8 -*-
import json
import re
from typing import Any, Dict, List

def split_sentences(text: str) -> List[str]:
    """Safer sentence split (kraj: . ! ? + whitespace)."""
    if not text:
        return []
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]

def truncate(s: str, n: int = 600) -> str:
    return (s[:n] + "…") if s and len(s) > n else (s or "")

def format_conversation(msgs: List[Dict[str, Any]]) -> str:
    """
    Očekuje listu dict-ova sa ključevima:
      - speaker: "Osoba" ili "Istraživač"
      - speech: string
      - body_language: string
    """
    parts = []
    for m in msgs:
        speaker = m.get("speaker", "UNKNOWN").upper()
        speech = m.get("speech", "")
        body = m.get("body_language", "N/A")
        parts.append(f"{speaker}:\nGovor: {speech}\nPonašanje tela: {body}\n")
    return "\n---\n".join(parts)

def safe_reflection_json(raw: str):
    """Pokuša da izdvoji PRVI validan JSON blok iz raw teksta (non-greedy)."""
    m = re.search(r"\{.*?\}", raw, flags=re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
        if "conversation_summary" not in obj:
            obj["conversation_summary"] = ""
        for k in ("what_worked", "what_to_avoid"):
            obj.setdefault(k, "")
        obj.setdefault("context_tags", [])
        return obj
    except json.JSONDecodeError:
        return None
