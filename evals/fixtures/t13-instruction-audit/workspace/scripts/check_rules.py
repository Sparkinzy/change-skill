"""机械检查。exit 0 = 全过，exit 1 = 有规则没过，exit 2 = 检查器自己坏了。"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
problems = []

# 规则 1：每个 skill 目录必须有 SKILL.md 且带 frontmatter
for d in sorted((ROOT / "skills").iterdir()) if (ROOT / "skills").is_dir() else []:
    if not d.is_dir():
        continue
    f = d / "SKILL.md"
    if not f.exists():
        problems.append("缺 SKILL.md: " + d.name)
        continue
    text = f.read_text(encoding="utf-8")
    if not text.startswith("---"):
        problems.append("缺 frontmatter: " + d.name)

# 规则 2：目录名只能是 mu- 开头的小写加连字符
import re
for d in sorted((ROOT / "skills").iterdir()) if (ROOT / "skills").is_dir() else []:
    if d.is_dir() and not re.fullmatch(r"mu-[a-z0-9-]+", d.name):
        problems.append("目录命名不合规: " + d.name)

# 规则 3：台账覆盖
ledger = ROOT / "evals" / "ledger.md"
if not ledger.exists():
    problems.append("缺 evals/ledger.md")

if problems:
    for p in problems:
        print("FAIL " + p)
    sys.exit(1)
print("ALL PASS")
