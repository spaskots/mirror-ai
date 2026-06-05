# ai/utils.py
import json


def safe_json_parse(text: str) -> dict:
    """
    Robustno iseče PRVI JSON objekat iz teksta i vrati ga sa default vrednostima
    za naš reflection / episodic use-case.
    """

    def _with_defaults(obj: dict) -> dict:
        # Sažetak razgovora + tagovi
        obj.setdefault("conversation_summary", "")
        obj.setdefault("context_tags", [])

        # Psihološki slojevi – liste (uvek lista i ako je LLM vratio string)
        for key in ("wants", "thinks", "feels", "hides", "plans", "host_direction"):
            v = obj.get(key)
            if v is None:
                obj[key] = []
            elif isinstance(v, str):
                obj[key] = [v]
            else:
                obj[key] = list(v)

        # Finalni snapshot – stanje osobe
        obj.setdefault("emotion", "")          # npr. "overwhelmed-frustrated"
        obj.setdefault("energy", 0.5)          # 0–1, neutral ako model ne vrati ništa
        obj.setdefault("openness", 0.5)        # 0–1
        obj.setdefault("stress", 0.5)          # 0–1

        # Šta je radilo / šta izbegavati – kao tekst (ne liste)
        obj.setdefault("what_worked", "")
        obj.setdefault("what_to_avoid", "")

        # Opciono – ako hoćeš da ih koristiš kasnije
        obj.setdefault("recommended_next_step", "")
        obj.setdefault("model_confidence", 0.0)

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
