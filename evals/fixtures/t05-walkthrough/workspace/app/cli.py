import json
from pathlib import Path

RECORDS = Path("data/records.json")


def main():
    rows = json.loads(RECORDS.read_text(encoding="utf-8"))
    print("{} 条记录，平均 {:.1f}".format(len(rows), sum(r["score"] for r in rows) / len(rows)))


if __name__ == "__main__":
    main()
