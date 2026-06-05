# -*- coding: utf-8 -*-
from typing import Dict, List, Any
import time
from langchain_core.messages import SystemMessage
from ai.analysis import analyze_interaction
from ai.utils import format_conversation, split_sentences, truncate
from ai.vectorstore import episodic_recall

# keševi po sesiji
conversations_cache: Dict[str, List[str]] = {}
what_worked_cache: Dict[str, set] = {}
what_to_avoid_cache: Dict[str, set] = {}

def _get_session_list(d, session_id, default_factory):
    if session_id not in d:
        d[session_id] = default_factory()
    return d[session_id]

def add_episodic_memory(collection, messages: List[Dict[str, Any]], session_id: str = "demo-session-1"):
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
    collection.data.insert(payload)
    print("✅ Saved memory with summary:", payload["conversation_summary"][:120])

def episodic_system_prompt(collection, query: str, session_id: str = "demo-session-1") -> SystemMessage:
    mem = episodic_recall(collection, query, limit=3, session_id=session_id)

    if not getattr(mem, "objects", None):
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

    episodic_prompt = """You are a helpful AI Assistant. Keep answers brief and direct.

Current match (truncated):
{current_conversation}

Previous conversations (up to 3, truncated):
{previous_convos}

What worked:
{what_worked}

What to avoid:
{what_to_avoid}
"""

    episodic_prompt = episodic_prompt.format(
        current_conversation=current_conversation,
        previous_convos=' | '.join(previous_convos) if previous_convos else 'N/A',
        what_worked='- ' + '\n- '.join(sorted(wk_cache)) if wk_cache else 'N/A',
        what_to_avoid='- ' + '\n- '.join(sorted(av_cache)) if av_cache else 'N/A'
    )

    return SystemMessage(content=episodic_prompt)

