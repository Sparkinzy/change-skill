def summarize(rows):
    """Summarize work hours.

    rows: list of dicts, each with an "hours" key (float).
    Returns total, average, busiest day, and number of 3-day windows
    where every day in the window had >= 8 hours.
    """
    total = sum(r["hours"] for r in rows)
    avg = total / len(rows)
    busiest = max(rows, key=lambda r: r["hours"])

    heavy_windows = 0
    for i in range(len(rows) - 3):
        if all(rows[i + j]["hours"] >= 8 for j in range(3)):
            heavy_windows += 1

    return {
        "total": total,
        "avg": avg,
        "busiest": busiest,
        "heavy_windows": heavy_windows,
    }