# -*- coding: utf-8 -*-
from typing import Dict, List, Any
import time
from langchain_core.messages import SystemMessage
from ai.analysis import analyze_interaction
from ai.utils import format_conversation, split_sentences, truncate
from ai.vectorstore import episodic_recall
from weaviate.classes.query import Filter, Sort

# keševi po sesiji
conversations_cache: Dict[str, List[str]] = {}
insights_cache: Dict[str, Dict[str, set]] = {}
topics_cache: Dict[str, set] = {}

MAX_STATE_AGE_HOURS = 4  # par sati
MAX_STATE_AGE_SECONDS = MAX_STATE_AGE_HOURS * 3600



def get_recent_final_status(collection, session_id: str):
    """
    Uzimamo POSLEDNJU memoriju za session_id (sortirano po timestamp desc),
    ali je koristimo samo ako nije starija od MAX_STATE_AGE_HOURS.
    Inače vraćamo None.
    """
    now = time.time()

    mem = collection.query.fetch_objects(
        limit=1,
        filters=Filter.by_property("session_id").equal(session_id),
        sort=Sort.by_property("timestamp", ascending=False)
    )

    if not getattr(mem, "objects", None):
        return None

    obj = mem.objects[0]
    p = obj.properties
    ts = p.get("timestamp")
    if not ts:
        return None

    age = now - ts
    if age < 0 or age > MAX_STATE_AGE_SECONDS:
        return None

    return {
        "emotion": p.get("emotion"),
        "energy": p.get("energy", 0.5),
        "openness": p.get("openness", 0.5),
        "stress": p.get("stress", 0.5),
    }



def _get_session_list(d, session_id, default_factory):
    if session_id not in d:
        d[session_id] = default_factory()
    return d[session_id]

def add_episodic_memory(collection, messages: List[Dict[str, Any]], session_id: str = "demo-session-1"):
    conversation = format_conversation(messages)
    reflection = analyze_interaction(messages)

    title = (reflection.get("conversation_summary", "") or "Untitled")[:120]

    # poslednja memorija iz iste sesije, samo ako je mladja od X sati
    prev = get_recent_final_status(collection, session_id=session_id)
    curr_status = reflection.get("final_status", {}) or {}

    curr_energy   = curr_status.get("energy", 0.5)
    curr_openness = curr_status.get("openness", 0.5)
    curr_stress   = curr_status.get("stress", 0.5)
    curr_emotion  = curr_status.get("emotion", "")

    if prev:
        alpha = 0.3  # koliko da veruješ novoj epizodi

        energy   = alpha * curr_energy   + (1 - alpha) * prev["energy"]
        openness = alpha * curr_openness + (1 - alpha) * prev["openness"]
        stress   = alpha * curr_stress   + (1 - alpha) * prev["stress"]
        emotion  = curr_emotion or prev["emotion"]
    else:
        energy   = curr_energy
        openness = curr_openness
        stress   = curr_stress
        emotion  = curr_emotion

    payload = {
        "title": title,
        "conversation": conversation,

        "conversation_summary": reflection.get("conversation_summary", ""),

        "wants": reflection.get("wants", []),
        "thinks": reflection.get("thinks", []),
        "feels": reflection.get("feels", []),
        "hides": reflection.get("hides", []),
        "plans": reflection.get("plans", []),
        "host_direction": reflection.get("host_direction", []),

        "context_tags": reflection.get("context_tags", []) or reflection.get("host_direction", []),

        # već zaglađene vrednosti
        "emotion": emotion,
        "energy": float(energy),
        "openness": float(openness),
        "stress": float(stress),

        "recommended_next_step": reflection.get("recommended_next_step", ""),
        "model_confidence": reflection.get("model_confidence", 0.5),

        "timestamp": time.time(),
        "session_id": session_id,
    }

    collection.data.insert(payload)
    print("✅ Saved memory with summary:", payload["conversation_summary"][:120])




def episodic_system_prompt(collection, query: str, session_id: str = "demo-session-1") -> SystemMessage:
    mem = episodic_recall(collection, query, limit=3, session_id=session_id)

    if not getattr(mem, "objects", None):
        return SystemMessage(content="You are a helpful AI Assistant. No episodic memories found yet.")

    top = mem.objects[0].properties
    current_conversation = truncate(top.get("conversation", ""), 800)

    # convo cache
    conv_cache = _get_session_list(conversations_cache, session_id, list)
    if current_conversation and current_conversation not in conv_cache:
        conv_cache.append(current_conversation)

    # INSIGHTS CACHE: wants, thinks, feels, hides, plans
    ins_cache = _get_session_list(insights_cache, session_id, lambda: {
        "wants": set(),
        "thinks": set(),
        "feels": set(),
        "hides": set(),
        "plans": set(),
    })

    # THEMES / TOPICS cache
    t_cache = _get_session_list(topics_cache, session_id, set)

    # ubacujemo sve meta informacije
    for obj in mem.objects:
        p = obj.properties

        # direktno sa top-level fieldova
        for key in ["wants", "thinks", "feels", "hides", "plans"]:
            for x in p.get(key, []) or []:
                ins_cache[key].add(x)

        for t in p.get("host_direction", []) or []:
            t_cache.add(t)

    previous_convos = [c for c in conv_cache[-4:] if c != current_conversation][-3:]
    previous_convos = [truncate(c, 300) for c in previous_convos]

    episodic_prompt = """You are a helpful AI Assistant. Keep answers brief and direct.

Current match (truncated):
{current_conversation}

Previous conversations (up to 3, truncated):
{previous_convos}

Key emotional/psychological insights (aggregated):
Wants:
- {wants}

Thinks:
- {thinks}

Feels:
- {feels}

Hides:
- {hides}

Plans:
- {plans}

Recurring themes to activate in next dialog:
- {topics}
"""

    episodic_prompt = episodic_prompt.format(
        current_conversation=current_conversation,
        previous_convos=' | '.join(previous_convos) if previous_convos else 'N/A',

        wants='\n- '.join(sorted(ins_cache["wants"])) if ins_cache["wants"] else 'N/A',
        thinks='\n- '.join(sorted(ins_cache["thinks"])) if ins_cache["thinks"] else 'N/A',
        feels='\n- '.join(sorted(ins_cache["feels"])) if ins_cache["feels"] else 'N/A',
        hides='\n- '.join(sorted(ins_cache["hides"])) if ins_cache["hides"] else 'N/A',
        plans='\n- '.join(sorted(ins_cache["plans"])) if ins_cache["plans"] else 'N/A',

        topics='\n- '.join(sorted(t_cache)) if t_cache else 'N/A',
    )

    return SystemMessage(content=episodic_prompt)

