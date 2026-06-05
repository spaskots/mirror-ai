# -*- coding: utf-8 -*-
from langchain_core.messages import SystemMessage
from langchain_core.output_parsers import JsonOutputParser
from ai.prompts import reflection_prompt
from ai.llm import get_llm
from ai.utils import safe_reflection_json, truncate, format_conversation

parser = JsonOutputParser()
_llm = get_llm()

def analyze_interaction(msgs):
    convo = format_conversation(msgs)
    try:
        return (reflection_prompt | _llm | parser).invoke({"conversation": convo})
    except Exception:
        raw = (reflection_prompt | _llm).invoke({"conversation": convo}).content
        obj = safe_reflection_json(raw)
        if obj is not None:
            return obj
        return {"conversation_summary": "Non-JSON output", "error": "parse_failed", "raw": truncate(raw, 800)}
