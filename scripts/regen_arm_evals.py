#!/usr/bin/env python3
"""重新生成 evals/arm-{A,B}.eval.yaml：skills 从 make_arms.arm_sources 读，cases 从 evals/cases/*.yaml 全量。"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import make_arms

plan = make_arms.arm_sources()
cases = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "evals" / "cases").glob("*.yaml"))
HEADER = "# A/B 全量对照：arm {arm}。由 scripts/regen_arm_evals.py 生成，勿手改。\n"

for arm in ("A", "B"):
    items = plan[arm]
    lines = [HEADER.format(arm=arm), "schema_version: v1alpha1\n", "environment:\n  type: none\n", "skills:\n"]
    for sid, _ in items:
        lines.append("  - source: local_path\n    path: evals/arms/%s/%s\n" % (arm, sid))
    lines.append("\nengine:\n  name: claude_code\n\ncases:\n  files:\n")
    for c in cases:
        lines.append("    - %s\n" % c)
    lines.append("  defaults:\n    timeout_seconds: 900\n    max_turns: 10\n\nreport:\n  formats: [json]\n  artifacts:\n    - transcript\n")
    out = ROOT / "evals" / ("arm-%s.eval.yaml" % arm)
    out.write_text("".join(lines), encoding="utf-8")
    print("%s: %d skills, %d cases -> %s" % (arm, len(items), len(cases), out.name))
