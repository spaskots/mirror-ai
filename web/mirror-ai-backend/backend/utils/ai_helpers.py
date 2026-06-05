from typing import Any, Dict, List

def _extract_current_state(props: Dict[str, Any]) -> Dict[str, Any]:
    """
    Vraća stanje osobe na kraju (iz poslednje epizode).
    Pretpostavlja da u kolekciji postoje polja:
      - emotion (TEXT)
      - energy, openness, stress (NUMBER)
      - wants, thinks, feels, hides, plans, host_direction (TEXT_ARRAY)
    """
    return {
        "emotion": props.get("emotion"),
        "energy": props.get("energy"),
        "openness": props.get("openness"),
        "stress": props.get("stress"),
        "wants": props.get("wants") or [],
        "thinks": props.get("thinks") or [],
        "feels": props.get("feels") or [],
        "hides": props.get("hides") or [],
        "plans": props.get("plans") or [],
        "host_direction": props.get("host_direction") or [],
    }


def _compute_trend(objs: List[Any]) -> Dict[str, Any]:
    """
    Prima listu weaviate objekata (već sortiranih po vremenu).
    Gleda PRVU i POSLEDNJU epizodu i računa:
      - numeric_trend: energy / stress / openness
      - qualitative_shift: promene u feels / wants
      - overall_direction: ('improving' / 'worsening' / 'mixed')
    """
    first = objs[0].properties
    last = objs[-1].properties

    def num(v):
        try:
            return float(v) if v is not None else None
        except (TypeError, ValueError):
            return None

    energy_start, energy_end = num(first.get("energy")), num(last.get("energy"))
    stress_start, stress_end = num(first.get("stress")), num(last.get("stress"))
    open_start, open_end = num(first.get("openness")), num(last.get("openness"))

    def direction(start, end, eps: float = 0.05) -> str | None:
        if start is None or end is None:
            return None
        if end > start + eps:
            return "up"
        if end < start - eps:
            return "down"
        return "stable"

    numeric_trend = {
        "energy": {
            "start": energy_start,
            "end": energy_end,
            "direction": direction(energy_start, energy_end),
            "change": (energy_end - energy_start)
                      if (energy_start is not None and energy_end is not None) else None,
        },
        "stress": {
            "start": stress_start,
            "end": stress_end,
            "direction": direction(stress_start, stress_end),
            "change": (stress_end - stress_start)
                      if (stress_start is not None and stress_end is not None) else None,
        },
        "openness": {
            "start": open_start,
            "end": open_end,
            "direction": direction(open_start, open_end),
            "change": (open_end - open_start)
                      if (open_start is not None and open_end is not None) else None,
        },
    }

    # feels / wants – set razlike
    first_feels = set(first.get("feels") or [])
    last_feels = set(last.get("feels") or [])
    first_wants = set(first.get("wants") or [])
    last_wants = set(last.get("wants") or [])

    qualitative_shift = {
        "new_feels": sorted(list(last_feels - first_feels)),
        "resolved_feels": sorted(list(first_feels - last_feels)),
        "persistent_feels": sorted(list(first_feels & last_feels)),
        "new_wants": sorted(list(last_wants - first_wants)),
    }

    dir_energy = numeric_trend["energy"]["direction"]
    dir_stress = numeric_trend["stress"]["direction"]

    if dir_energy == "up" and dir_stress == "down":
        overall = "improving"
    elif dir_energy == "down" and dir_stress == "up":
        overall = "worsening"
    else:
        overall = "mixed"

    return {
        "numeric_trend": numeric_trend,
        "qualitative_shift": qualitative_shift,
        "overall_direction": overall,
    }
