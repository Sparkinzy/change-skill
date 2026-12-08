import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "records.json"


def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


def average(rows):
    return sum(r["score"] for r in rows) / len(rows)
