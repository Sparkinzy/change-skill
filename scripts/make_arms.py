#!/usr/bin/env python3
'''把两组的技能菜单摊成实体目录，供 skill-up 各自装载。

用法：
  python scripts/make_arms.py            # 生成 evals/arms/{A,B}
  python scripts/make_arms.py --check    # 只核对，不写

A 组 = 冻结的 15 项基线（baseline/2026-12-08-A-15skills/skills），全批对照用。
B 组 = manifest 里的 active（最终候选 9 项，path 指向 candidates/final/skills）。
两边都不含 *-workspace、.env、__pycache__。
'''
import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARMS = ROOT / 'evals' / 'arms'
BASELINE = ROOT.parent / 'baseline' / '2026-12-08-A-15skills' / 'skills'
SKIP = {'__pycache__', '.env'}


def manifest():
    return json.loads((ROOT / 'release' / 'manifest.json').read_text(encoding='utf-8'))


def arm_sources():
    m = manifest()
    skills = m['skills']
    active = [(sid, ROOT / spec['path']) for sid, spec in sorted(skills.items())]
    # A 固定取冻结的 15 项基线，不随 manifest/候选变化。
    old = [(d.name, d) for d in sorted(BASELINE.iterdir())
           if d.is_dir() and (d / 'SKILL.md').is_file()]
    return {'A': old, 'B': active}


def ignore(_dir, names):
    return [n for n in names if n in SKIP or n.endswith('.pyc')]


def materialize(check=False):
    plan = arm_sources()
    report = {}
    for arm, items in plan.items():
        dest = ARMS / arm
        missing = [(sid, p) for sid, p in items if not (p / 'SKILL.md').is_file()]
        if missing:
            raise SystemExit('arm %s 缺 SKILL.md：%s' % (arm, ', '.join(s for s, _ in missing)))
        names = [sid for sid, _ in items]
        if len(names) != len(set(names)):
            raise SystemExit('arm %s 有重名技能：%s' % (arm, names))
        report[arm] = names
        if check:
            continue
        if dest.exists():
            shutil.rmtree(dest)
        dest.mkdir(parents=True)
        for sid, src in items:
            shutil.copytree(src, dest / sid, ignore=ignore)
    return report


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true', help='只核对源，不写盘')
    a = ap.parse_args(argv)
    rep = materialize(check=a.check)
    for arm in sorted(rep):
        print('%s: %d 个入口 -> %s' % (arm, len(rep[arm]), ', '.join(rep[arm])))
    if not a.check:
        print('写出到 %s' % ARMS.relative_to(ROOT).as_posix())
    return 0


if __name__ == '__main__':
    sys.exit(main())
