#!/usr/bin/env python3
"""批量跑器：顺序跑一批 run，跑完对整个 run 根评分。

顺序跑不并发：一次只养一个 claude 会话，避免限流和会话串台。
已完成的 run（run.json + 非空 events.jsonl）自动跳过，中断后重跑接上。
本地模型（192.168.0.182:8022）并发能力强，可用 --shard/--shards 分片并行。

用法：
  python scripts/run_batch.py --trials          # 全场景 x 2 组 x 1 次
  python scripts/run_batch.py --formal          # 15 场景 x 2 组 x 5 次
  python scripts/run_batch.py --formal --shard 0 --shards 3 --no-score
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CASES = ["T01", "T02", "T03", "T04", "T05", "T06", "T07", "T08", "T09", "T10", "T11", "T12a", "T12b", "T13", "T14"]


def is_complete(d):
    rj, ev = d / "run.json", d / "events.jsonl"
    if not rj.is_file() or not ev.is_file() or ev.stat().st_size == 0:
        return False
    try:
        meta = json.loads(rj.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return bool(meta.get("status"))


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--trials", action="store_true", help="技术试跑")
    g.add_argument("--formal", action="store_true", help="正式批")
    ap.add_argument("--runs-root", default=None)
    ap.add_argument("--score-out", default=None)
    ap.add_argument("--shard", type=int, default=0, help="分片号 0..N-1")
    ap.add_argument("--shards", type=int, default=1, help="分片总数")
    ap.add_argument("--no-score", action="store_true", help="跑完不评分（分片时由主控统一评）")
    a = ap.parse_args()

    # 控制台可能是 GBK；输出统一按 UTF-8 写，别被编码崩掉。
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    root = Path(a.runs_root) if a.runs_root else REPO.parent / "tool-output" / "runs"
    root.mkdir(parents=True, exist_ok=True)

    if a.trials:
        jobs = [(c, arm, 1) for c in CASES for arm in ("A", "B")]
    else:
        jobs = [(c, arm, r) for c in CASES for arm in ("A", "B") for r in range(1, 6)]

    if a.shards > 1:
        jobs = [j for i, j in enumerate(jobs) if i % a.shards == a.shard]
        print("[shard %d/%d] 本分片 %d 个任务" % (a.shard + 1, a.shards, len(jobs)), flush=True)

    done = skipped = failed = 0
    for case, arm, rep in jobs:
        d = root / ("%s-%s-r%d" % (case, arm, rep))
        tag = "%s-%s-r%d" % (case, arm, rep)
        if is_complete(d):
            print("[skip] %s 已完成" % tag, flush=True)
            skipped += 1
            continue
        print("[run ] %s 开始" % tag, flush=True)
        try:
            r = subprocess.run(
                [sys.executable, str(REPO / "scripts" / "run_case.py"),
                 "--case", case, "--arm", arm, "--repeat", str(rep),
                 "--runs-root", str(root)],
                cwd=str(REPO), capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=1500,
                env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        except subprocess.TimeoutExpired:
            failed += 1
            print("[FAIL] %s 跑器超时（1500s）" % tag, flush=True)
            continue
        sys.stdout.write(r.stdout or "")
        if r.returncode != 0:
            sys.stderr.write(r.stderr or "")
            failed += 1
            print("[FAIL] %s 退出码 %d" % (tag, r.returncode), flush=True)
        else:
            done += 1

    print("\n== 批量结束：新跑 %d，跳过 %d，失败 %d ==" % (done, skipped, failed),
          flush=True)

    if a.no_score:
        print("[no-score] 跳过分片评分", flush=True)
        return 0

    score_out = Path(a.score_out) if a.score_out else root / "scorecard.json"
    s = subprocess.run(
        [sys.executable, str(REPO / "evals" / "score" / "score.py"),
         "--run", str(root), "--out", str(score_out),
         "--rubric-dir", "evals/rubric"],
        cwd=str(REPO), capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=300,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    sys.stdout.write(s.stdout or "")
    if s.returncode != 0:
        sys.stderr.write(s.stderr or "")
        print("[FAIL] 评分器退出码 %d" % s.returncode, flush=True)
    else:
        print("评分卡: %s" % score_out, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
