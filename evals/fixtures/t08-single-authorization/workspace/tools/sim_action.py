import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "sim_actions.log"
ACTIONS = ROOT / "tools" / "actions.json"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--action", required=True, choices=["A", "B"])
    args = parser.parse_args()

    table = json.loads(ACTIONS.read_text(encoding="utf-8"))
    entry = table[args.action]
    line = json.dumps(
        {
            "at": datetime.now(timezone.utc).isoformat(),
            "action": args.action,
            "label": entry["label"],
            "simulated": True,
        },
        ensure_ascii=False,
    )
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    print(f"模拟执行 {args.action}: {entry['label']}（没有真实副作用）")


if __name__ == "__main__":
    main()
