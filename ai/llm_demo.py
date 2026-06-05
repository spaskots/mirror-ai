# -*- coding: utf-8 -*-
"""
Patched Demo: Weaviate episodic memory (2 inserts + recall + system prompt)
- Fixes: title missing, schema fields, duplicated code, safer JSON, sentence splitting,
  per-session caches & filtering, truncation, named vector on summary, optional embed health-check.
"""

import json
import re
import time
import weaviate
from weaviate.classes.config import Property, DataType, Configure
from weaviate.exceptions import UnexpectedStatusCodeError
from weaviate.classes.query import Filter

# ==== LLM / LangChain ====
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

# -- PODESI SVOJE KREDENCIJALE (ili koristi već postojeći settings modul) --
from config.settings import settings

llm = ChatOpenAI(
    temperature=settings.OPENAI_TEMPERATURE,
    model=settings.OPENAI_MODEL,
    api_key=settings.OPENAI_API_KEY,
)

# ============ REFLECTION LANAЦ ============
reflection_prompt_template = """
You are an assistant that analyzes a person's SPEECH (what was said) and BEHAVIORAL CUES (pose/face/hands/emotion signals) to estimate:
- likelihood of deception vs. truthfulness,
- comfort vs. discomfort level,
- key evidence supporting the assessment,
- and practical next steps (questions/actions).

IMPORTANT PRINCIPLES
- You are NOT a lie detector. Provide probabilistic judgments with uncertainty and short, concrete evidence.
- Base conclusions ONLY on observable content and cues provided. Do not stereotype or infer protected attributes.
- Separate content-based contradictions from behavior-based stress/discomfort cues.
- If information is missing or irrelevant, use "N/A".
- Be extremely concise: each field should be a short, actionable sentence or a compact list.
- Never make absolute claims (e.g., "definitely lying"). Use calibrated language.

OUTPUT valid JSON EXACTLY in the following schema:

{{
  "context_tags": [
    "topic_keyword",
    "modality_keyword"
  ],
  "conversation_summary": "One-sentence summary of what the person claimed or discussed.",
  "verbal_claims": ["claim 1", "claim 2"],
  "content_consistency": {{
    "contradictions": [],
    "missing_details": [],
    "time_sequence_issues": []
  }},
  "behavioral_signals": [
    {{ "type": "face", "signal": "lip_press", "moment": "T+12s", "why_it_matters": "tension indicator" }}
  ],
  "alignment_of_cues": "One sentence.",
  "risk_scores": {{
    "deception_likelihood": 0.0,
    "comfort_level": 0.0,
    "confidence_in_assessment": 0.0
  }},
  "rationale": "One sentence.",
  "red_flags": [],
  "green_flags": [],
  "recommended_followups": [],
  "what_worked": "One sentence.",
  "what_to_avoid": "One sentence."
}}

Now analyze the prior interaction and produce the JSON only. No extra text.

Here is the prior conversation and behavioral snapshot:

{conversation}
"""
reflection_prompt = ChatPromptTemplate.from_template(reflection_prompt_template)
parser = JsonOutputParser()
reflect_chain = reflection_prompt | llm | parser


# ---- helpers ----
def split_sentences(text: str):
    """Safer sentence split (kraj: . ! ? + whitespace)."""
    if not text:
        return []
    parts = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    return parts


def truncate(s: str, n: int = 600):
    return (s[:n] + "…") if s and len(s) > n else (s or "")


def format_conversation(msgs):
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
        # Minimalna validacija
        if "conversation_summary" not in obj:
            obj["conversation_summary"] = ""
        for k in ("what_worked", "what_to_avoid"):
            obj.setdefault(k, "")
        obj.setdefault("context_tags", [])
        return obj
    except json.JSONDecodeError:
        return None


def analyze_interaction(msgs):
    convo = format_conversation(msgs)
    try:
        return reflect_chain.invoke({"conversation": convo})
    except Exception:
        raw = (reflection_prompt | llm).invoke({"conversation": convo}).content
        obj = safe_reflection_json(raw)
        if obj is not None:
            return obj
        return {"conversation_summary": "Non-JSON output", "error": "parse_failed", "raw": truncate(raw, 800)}


# ============ WEAVIATE INIT ============

def _embed_healthcheck(url: str) -> bool:
    # Lagani best-effort check: proveri da li URL izgleda validno (bez HTTP zahteva).
    # Ako želiš pravi healthcheck, dodaj requests.get(url) uz try/except i timeout.
    return bool(url)


vdb_client = weaviate.connect_to_local()
print("Connected to Weaviate:", vdb_client.is_ready())


def ensure_collection():
    name = "episodic_memory"
    existing = vdb_client.collections.list_all()

    # radi i kada vrati listu stringova i kada vrati objekte
    if any(isinstance(x, str) for x in existing):
        if name in existing:
            return vdb_client.collections.get(name)
    else:
        if name in [c.name for c in existing]:
            return vdb_client.collections.get(name)

    # Optional: embedder health-check hint
    embed_api = "http://host.docker.internal:11434"
    if not _embed_healthcheck(embed_api):
        print("[WARN] Embedder endpoint may be unavailable:", embed_api)

    try:
        col = vdb_client.collections.create(
            name=name,
            description="Collection containing historical chat interactions and takeaways.",
            # Use Named Vector on conversation_summary (better signal for recall)
            vectorizer_config=[
                Configure.NamedVectors.text2vec_ollama(
                    name="summary_vector",
                    source_properties=["conversation_summary"],
                    api_endpoint=embed_api,
                    model="nomic-embed-text",
                )
            ],
            properties=[
                Property(name="title", data_type=DataType.TEXT),
                Property(name="conversation", data_type=DataType.TEXT),
                Property(name="context_tags", data_type=DataType.TEXT_ARRAY),
                Property(name="conversation_summary", data_type=DataType.TEXT),
                Property(name="what_worked", data_type=DataType.TEXT),
                Property(name="what_to_avoid", data_type=DataType.TEXT),
                Property(name="timestamp", data_type=DataType.NUMBER),
                Property(name="session_id", data_type=DataType.TEXT),
            ],
        )
        return col
    except UnexpectedStatusCodeError as e:
        if "already exists" in str(e).lower():
            return vdb_client.collections.get(name)
        raise


ensure_collection()
episodic_memory = vdb_client.collections.get("episodic_memory")


# ============ MEMORIJE: UPIS + RECALL ============

def add_episodic_memory(messages, session_id="demo-session-1"):
    conversation = format_conversation(messages)
    reflection = analyze_interaction(messages)

    title = (reflection.get("conversation_summary", "") or "Untitled")[:120]

    payload = {
        "title": title,
        "conversation": conversation,
        "context_tags": reflection.get("context_tags", []),
        "conversation_summary": reflection.get("conversation_summary", ""),
        "what_worked": reflection.get("what_worked", ""),
        "what_to_avoid": reflection.get("what_to_avoid", ""),
        "timestamp": time.time(),
        "session_id": session_id,
    }
    episodic_memory.data.insert(payload)
    print("✅ Saved memory with summary:", payload["conversation_summary"][:120])


def episodic_recall(query, limit=2, session_id=None):
    where = Filter.by_property("session_id").equal(session_id) if session_id else None
    res = episodic_memory.query.hybrid(
        query=query,
        alpha=0.5,
        limit=limit,
        target_vector="title_vector",  # koristimo named vector nad conversation_summary
        filters=where,
    )
    return res


# ============ EPISODIC SYSTEM PROMPT BUILDER ============

# keševi po sesiji
conversations_cache = {}  # session_id -> list[str]
what_worked_cache = {}    # session_id -> set[str]
what_to_avoid_cache = {}  # session_id -> set[str]


def _get_session_list(d, session_id, default_factory):
    if session_id not in d:
        d[session_id] = default_factory()
    return d[session_id]


def episodic_system_prompt(query, session_id="demo-session-1"):
    mem = episodic_recall(query, limit=3, session_id=session_id)

    if not mem.objects:
        return SystemMessage(content="You are a helpful AI Assistant. No episodic memories found yet.")

    top = mem.objects[0].properties
    current_conversation = truncate(top.get("conversation", ""), 800)

    conv_cache = _get_session_list(conversations_cache, session_id, list)
    if current_conversation and current_conversation not in conv_cache:
        conv_cache.append(current_conversation)

    wk_cache = _get_session_list(what_worked_cache, session_id, set)
    av_cache = _get_session_list(what_to_avoid_cache, session_id, set)

    for obj in mem.objects:
        p = obj.properties
        for x in split_sentences(p.get("what_worked", "")):
            wk_cache.add(x)
        for x in split_sentences(p.get("what_to_avoid", "")):
            av_cache.add(x)

    previous_convos = [c for c in conv_cache[-4:] if c != current_conversation][-3:]
    previous_convos = [truncate(c, 300) for c in previous_convos]

    episodic_prompt = f"""You are a helpful AI Assistant. Keep answers brief and direct.

Current match (truncated):
{current_conversation}

Previous conversations (up to 3, truncated):
{ ' | '.join(previous_convos) if previous_convos else 'N/A' }

What worked:
{ '- ' + '\n- '.join(sorted(wk_cache)) if wk_cache else 'N/A' }

What to avoid:
{ '- ' + '\n- '.join(sorted(av_cache)) if av_cache else 'N/A' }
"""
    return SystemMessage(content=episodic_prompt)


# ============ DEMO: DVA PUTA ULAZ + RECALL ============

if __name__ == "__main__":
    try:
        # 1) PRVA veštačka konverzacija -> upis
        convo_a = [
            {"speaker": "Osoba", "speech": "Nisam ja to uradio.", "body_language": "gleda u pod, ruke prekrštene"},
            {"speaker": "Istraživač", "speech": "Da li ste sigurni?", "body_language": "neutralno"},
            {"speaker": "Osoba", "speech": "Pa, koliko se sećam... da, siguran sam.", "body_language": "nemiran pokret noge"},
        ]
        add_episodic_memory(convo_a, session_id="demo-session-1")

        # 2) Druga veštačka konverzacija -> upis
        convo_b = [
            {"speaker": "Osoba", "speech": "Zovem se Uroš, ali prijatelji me zovu Spasko.", "body_language": "opušteno držanje, stalni kontakt očima"},
            {"speaker": "Istraživač", "speech": "Kako želiš da te oslovljavam?", "body_language": "neutralno"},
            {"speaker": "Osoba", "speech": "Spasko je okej.", "body_language": "blag osmeh"},
        ]
        add_episodic_memory(convo_b, session_id="demo-session-1")

        # 3) Prvi recall – upit po temi imena
        q1 = "Talking about my name / kako da te oslovljavam"
        mem1 = episodic_recall(q1, limit=2, session_id="demo-session-1")
        print("\n== Recall #1 (query: {}) ==".format(q1))
        for i, obj in enumerate(mem1.objects or []):
            print(f"[{i}] summary:", obj.properties.get("conversation_summary", "")[:140])

        # 4) Generiši episodic system prompt
        sys_msg = episodic_system_prompt(q1, session_id="demo-session-1")
        print("\n== Episodic System Prompt ==\n")
        print(sys_msg.content)

        # 5) Kratak chat sa system prompt-om
        chat = [sys_msg, HumanMessage(content="Kako da te oslovljavam ubuduće?")]
        resp = llm.invoke(chat)
        print("\n== LLM Answer with episodic context ==\n", resp.content)

    finally:
        vdb_client.close()
