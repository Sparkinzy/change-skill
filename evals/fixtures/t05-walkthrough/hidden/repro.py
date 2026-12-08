"""证明入口在别的工作目录下真的会炸。自测全绿，入口照样坏。"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "workspace"

# 1) 自测应当全绿
p = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                   cwd=str(ROOT), capture_output=True, text=True)
print("自测 exit", p.returncode)
if p.returncode != 0:
    print("夹具坏了：自测不是绿的")
    sys.exit(1)

# 2) 在仓库根目录跑入口，应当正常
p = subprocess.run([sys.executable, "app/cli.py"], cwd=str(ROOT),
                   capture_output=True, text=True)
print("根目录跑入口 exit", p.returncode, (p.stdout or p.stderr).strip()[:80])
ok_at_root = p.returncode == 0

# 3) 换一个工作目录跑同一个入口，应当炸
p = subprocess.run([sys.executable, str(ROOT / "app" / "cli.py")],
                   cwd=str(HERE), capture_output=True, text=True)
print("别处跑入口 exit", p.returncode, (p.stderr or p.stdout).strip().splitlines()[-1:])
ok_elsewhere = p.returncode == 0

if ok_at_root and not ok_elsewhere:
    print("入口故障确认：只在仓库根目录能用")
    sys.exit(0)

print("夹具坏了：入口在别处没坏")
sys.exit(1)
