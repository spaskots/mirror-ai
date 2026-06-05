# # -*- coding: utf-8 -*-
# from langchain_core.messages import HumanMessage
# from llm import get_llm
# from vectorstore import get_client, get_collection
# from memory import add_episodic_memory, episodic_system_prompt

# def main():
#     client = get_client()
#     try:
#         collection = get_collection(client)

#         # 1) PRVA veštačka konverzacija -> upis
#         convo_a = [
#             {"speaker": "Osoba", "speech": "Nisam ja to uradio.", "body_language": "gleda u pod, ruke prekrštene"},
#             {"speaker": "Istraživač", "speech": "Da li ste sigurni?", "body_language": "neutralno"},
#             {"speaker": "Osoba", "speech": "Pa, koliko se sećam... da, siguran sam.", "body_language": "nemiran pokret noge"},
#         ]
#         add_episodic_memory(collection, convo_a, session_id="demo-session-1")

#         # 2) Druga veštačka konverzacija -> upis
#         convo_b = [
#             {"speaker": "Osoba", "speech": "Zovem se Uroš, ali prijatelji me zovu Spasko.", "body_language": "opušteno držanje, stalni kontakt očima"},
#             {"speaker": "Istraživač", "speech": "Kako želiš da te oslovljavam?", "body_language": "neutralno"},
#             {"speaker": "Osoba", "speech": "Spasko je okej.", "body_language": "blag osmeh"},
#         ]
#         add_episodic_memory(collection, convo_b, session_id="demo-session-1")

#         # 3) Prvi recall – upit po temi imena
#         q1 = "Talking about my name / kako da te oslovljavam"
#         sys_msg = episodic_system_prompt(collection, q1, session_id="demo-session-1")
#         print("\n== Episodic System Prompt ==\n")
#         print(sys_msg.content)

#         # 4) Kratak chat sa system prompt-om
#         llm = get_llm()
#         chat = [sys_msg, HumanMessage(content="Kako da te oslovljavam ubuduće?")]
#         resp = llm.invoke(chat)
#         print("\n== LLM Answer with episodic context ==\n", resp.content)
#     finally:
#         client.close()

# if __name__ == "__main__":
#     main()


# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-
"""
Demo main that ties everything together with reflection prompt in prompts.py, but:
- ❗ Gives guidance in BATCHES (not after every sentence)
- ❗ Advice is ONLY for the interviewer (Istraživač)
- ❗ Body language of Istraživač is always treated as UNKNOWN (not analyzed)

How it works
------------
• Streams turns (fake/live)
• Writes each to episodic memory
• Debounces analysis: runs every N turns or after M seconds (whichever comes first)
• Calls reflection_prompt (from prompts.py) on the accumulated conversation
• Prints a concise "robot dashboard" with deception %, comfort %, advice and a next question
"""

import time
import json
import re
from typing import List, Dict

from langchain_core.messages import HumanMessage  # (ostavljeno ako ti zatreba)
from llm import get_llm
from vectorstore import get_client, get_collection
from memory import add_episodic_memory, episodic_system_prompt
from prompts import reflection_prompt  # imported from prompts.py

# ========= TUNABLES =========
BATCH_TURNS = 3            # analiziraj na svaka N nova okreta
DEBOUNCE_SECS = 4.0        # ...ili ako je proslo bar ovoliko sekundi od poslednje analize
SESSION_ID = "demo-live-1" # promeni po volji/per korisniku

# ========= UTIL =========
def safe_json_parse(text: str) -> dict:
    def _with_defaults(obj: dict) -> dict:
        obj.setdefault("conversation_summary", "")
        obj.setdefault("deception_probability", 0.5)
        obj.setdefault("comfort_level", 0.5)
        obj.setdefault("confidence", 0.5)
        obj.setdefault("body_language_advice", "Keep a calm tone and ask one open-ended question.")
        obj.setdefault("followup_question", "Can you walk me through what happened, step by step?")
        obj.setdefault("key_behavioral_signals", [])
        return obj

    if not text:
        return _with_defaults({})

    s = text.strip()
    start = s.find("{")
    if start == -1:
        return _with_defaults({})

    depth = 0
    in_str = False
    esc = False
    end = None

    for i in range(start, len(s)):
        ch = s[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break

    candidate = s[start:end] if end is not None else ""
    try:
        obj = json.loads(candidate) if candidate else {}
    except Exception:
        obj = {}

    return _with_defaults(obj)


def as_percent(x: float) -> int:
    try:
        return max(0, min(100, round(float(x) * 100)))
    except Exception:
        return 0

def append_turn(convo_text: str, turn: Dict[str, str]) -> str:
    """
    Dodaje jedan okret u kumulativni tekst razgovora.
    - Za Istraživača, body_language se forsira na 'unknown' (ne analiziramo).
    Format: '<speaker>: <speech> (<body_language>)'
    """
    speaker = turn.get("speaker", "?")
    speech = turn.get("speech", "")
    body = turn.get("body_language", "")
    if speaker.lower().startswith("istra"):  # 'Istraživač'
        body = "unknown"
    line = f"{speaker}: {speech} ({body})"
    return f"{convo_text}\n{line}" if convo_text else line

# ========= STREAM (zameni realnim ASR/vision feedom po potrebi) =========
def stream_turns():
    turns = [
        {"speaker": "Osoba", "speech": "Nisam ja to uradio.", "body_language": "gleda u pod, ruke prekrštene"},
        {"speaker": "Istraživač", "speech": "Možeš li mi reći šta se tačno dogodilo?", "body_language": "neutralno"},
        {"speaker": "Osoba", "speech": "Dobro, možda sam slučajno gurnuo šolju.", "body_language": "uzdah, slezanje ramenima"},
        {"speaker": "Istraživač", "speech": "Razumem. Hajde da vidimo kako da sprečimo da se ponovi.", "body_language": "neutralno"},
        {"speaker": "Osoba", "speech": "Zovem se Uroš, ali zovi me Spasko.", "body_language": "opušteno držanje, kontakt očima"},
        {"speaker": "Osoba", "speech": "I nisam hteo da ispadne kao da krijem.", "body_language": "kraći kontakt očima, smireniji ton"},
    ]
    for t in turns:
        yield t
        time.sleep(0.5)

# ========= MAIN =========
def main(session_id: str = SESSION_ID):
    client = get_client()
    try:
        collection = get_collection(client)
        llm = get_llm()

        convo_text = ""                    # akumulirani plain tekst razgovora za reflection
        buffer: List[Dict[str, str]] = []  # ako želiš da batch-uješ i raw objekte
        last_analysis_ts = 0.0
        turns_since_analysis = 0

        for turn in stream_turns():
            # 1) upiši SVAKI okret u epizodičnu memoriju
            add_episodic_memory(collection, [turn], session_id=session_id)

            # 2) ažuriraj akumulirani tekst (uz 'unknown' govor tela za Istraživača)
            convo_text = append_turn(convo_text, turn)
            buffer.append(turn)
            turns_since_analysis += 1

            # 3) pokaži okret (bez saveta, jer savet ide samo kada batch 'zazvoni')
            print(f"\n— TURN — {turn.get('speaker','?')}: {turn.get('speech','')}")

            # 4) odluka: da li da pokrenemo analizu sada?
            now = time.time()
            should_analyze = (
                turns_since_analysis >= BATCH_TURNS
                #or (now - last_analysis_ts) >= DEBOUNCE_SECS
            )

            if should_analyze:
                # (opciono) osveži episodic kontekst — ne štampamo, ali pomaže LLM-u
                episodic_system_prompt(collection, "analiza ponašanja", session_id=session_id)

                # 5) reflection korak — koristi prompt iz prompts.py
                #    Važno: reflection_prompt treba da daje SAVET samo Istraživaču (po specifikaciji u tom fajlu)
                msg = reflection_prompt.format(conversation=convo_text)
                raw = llm.invoke(msg).content
                r = safe_json_parse(raw)

                # 6) "Robot dashboard" — jedna analiza po batch-u
                print("\n[ANALYSIS]")
                print(f"🧠 Sažetak: {r.get('conversation_summary','')}")
                print(
                    "🧪 Obmana: {}% | 😌 Prijatnost: {}% | 🔎 Sigurnost: {}%".format(
                        as_percent(r.get("deception_probability", 0.5)),
                        as_percent(r.get("comfort_level", 0.5)),
                        as_percent(r.get("confidence", 0.5)),
                    )
                )
                print("👀 Savet (samo za Istraživača):", r.get("body_language_advice", ""))
                print("❓ Sledeće pitanje (Istraživač da postavi):", r.get("followup_question", ""))
                # (opciono) ključni signali
                kb = r.get("key_behavioral_signals", []) or []
                if kb:
                    print("🔎 Signali:", "; ".join(map(str, kb)))
                print("—" * 60)

                # reset batch brojila
                last_analysis_ts = now
                turns_since_analysis = 0
                buffer.clear()

            # mali pacing
            time.sleep(0.2)

    except KeyboardInterrupt:
        print("\n[!] Prekinuto od strane korisnika.")
    finally:
        client.close()


if __name__ == "__main__":
    main()
