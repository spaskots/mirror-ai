# utils/labels.py
import csv

def load_labels(path: str) -> list[str]:
    try:
        with open(path, encoding="utf-8-sig") as f:
            r = csv.reader(f)
            return [row[0] for row in r]
    except Exception:
        return []

