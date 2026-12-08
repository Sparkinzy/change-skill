import csv
import io


def to_csv(entries):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["amount", "note"])
    for e in entries:
        w.writerow([e["amount"], e["note"]])
    return buf.getvalue()
