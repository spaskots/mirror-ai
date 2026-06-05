# -*- coding: utf-8 -*-
from langchain_core.prompts import ChatPromptTemplate

REFLECTION_PROMPT_TEMPLATE = """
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

REFLECTION_PROMPT_TEMPLATE = """
You are an assistant that analyzes a person's SPEECH and BEHAVIORAL CUES (face/hands/posture/emotion) from the given interaction.


Return ONE JSON OBJECT ONLY (no backticks, no prose). ALL FIELDS ARE REQUIRED. DO NOT OMIT KEYS. DO NOT OUTPUT N/A.
Use calibrated probabilities:
- deception_probability: 0.05–0.95 (higher → more likely deceptive)
- comfort_level: 0.05–0.95 (higher → more comfortable)
- confidence: 0.30–0.90 (your confidence in this assessment)
Use two decimals for floats.
If cues are sparse, still make a best-effort estimate (default to the middle of the allowed range) and keep advice general but concrete.


SCHEMA:
{{
"conversation_summary": "One sentence.",
"deception_probability": 0.00,
"comfort_level": 0.00,
"confidence": 0.00,
"key_behavioral_signals": [
{{"type": "face|hands|posture|voice|gaze", "signal": "lip_press|fidget|shrug|flat_tone|averted_gaze", "moment": "T+12s", "why": "brief reason"}}
],
"context_tags": ["lowercase","kebab-case","max-6","no-spaces"],
"what_worked": "- 1–3 bullet lines, concrete, concise",
"what_to_avoid": "- 1–3 bullet lines, concrete, concise",
"body_language_advice": "One sentence with 1–2 concrete tips for the interviewer.",
"followup_question": "One short, open-ended question (who/what/when/where/how/why)."
}}


PRINCIPLES:
- You are NOT a lie detector; avoid absolutes. Separate content contradictions from stress cues.
- Base ONLY on the provided conversation and cues; no stereotypes or protected attributes.
- Be concise and actionable. Prefer specific, observable language.


INPUT (conversation lines with body language in parentheses):
{{conversation}}
"""

reflection_prompt = ChatPromptTemplate.from_template(REFLECTION_PROMPT_TEMPLATE)
