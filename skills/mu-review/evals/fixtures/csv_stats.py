def weekly_report(rows):
    """rows: list of dicts with "day" (str) and "hours" (float).

    Returns:
      - total_hours: sum of all hours
      - heavy_streak: longest run of consecutive days with more than 8 hours
      - weekend_avg: average hours on rows whose day is "Sat" or "Sun"
      - peak_day: the day with the most hours
    """
    total = 0.0
    streak = 0
    best = 0
    for r in rows:
        total += r["hours"]
        if r["hours"] > 8:
            streak += 1
            best = max(best, streak)

    weekend = [r["hours"] for r in rows if r["day"] in ("Sat", "Sun")]
    weekend_avg = sum(weekend) / len(weekend) if weekend else 0

    peak = rows[0]
    for r in rows[1:]:
        if r["hours"] > peak["hours"]:
            peak = r

    return {
        "total_hours": total,
        "heavy_streak": best,
        "weekend_avg": weekend_avg,
        "peak_day": peak["day"],
    }