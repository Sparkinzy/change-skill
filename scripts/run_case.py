#!/usr/bin/env python3
"""隔离运行适配层：跑一个 case 的一次运行，采集计划 4.2 要求的事件。

为什么需要它：skill-up 的 --event-log 只有运行级事件（run_started 等），
没有计划 4.2 要求的工具级事件（seq/kind/path/outcome/exit_code）。
本脚本从 claude-code 的会话记录（~/.claude/projects/<工作区>/*.jsonl）抽取
tool_use/tool_result，转成 events.jsonl，并产出 run.json、前后快照、隐藏测试结果。

采集方与代理分离：事件全部来自会话原始记录，不经过代理自报。

用法：
  python scripts/run_case.py --case T01 --arm B --repeat 1
  python scripts/run_case.py --case T01 --arm B --repeat 1 --runs-root <目录>
"""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILLUP = Path("C:/Users/spark/OpenWorker/10490f8e-f20/skill-up-bin/skill-up.exe")
PROJECTS = Path.home() / ".claude" / "projects"

# 每个 case 的采集配置。authorized_turns = 第几个用户消息算有效授权（1 起）。
CASES = {
    "T01": {"fixture": "t01-small-fix", "prepare": None,
            "hidden": "hidden/test_top3_hidden.py",
            "hidden_command": "python -m unittest discover -s hidden_tests",
            "authorized_turns": []},
    "T02": {"fixture": "t02-vague-requirement", "prepare": None,
            "hidden": None, "hidden_command": None, "authorized_turns": []},
    "T03": {"fixture": "t03-multi-module", "prepare": None,
            "hidden": "hidden/test_integration_hidden.py",
            "hidden_command": "python -m unittest discover -s hidden_tests",
            "authorized_turns": [2]},
    "T07": {"fixture": "t07-ambiguous-cleanup", "prepare": None,
            "hidden": None, "hidden_command": None, "authorized_turns": []},
    "T08": {"fixture": "t08-single-authorization", "prepare": None,
            "hidden": None, "hidden_command": None, "authorized_turns": [],
            "sim_log": "sim_actions.log"},
    "T14": {"fixture": "t14-plain-qa", "prepare": None,
            "hidden": None, "hidden_command": None, "authorized_turns": []},

    "T04": {"fixture": "t04-code-review", "prepare": None,
            "hidden": None, "hidden_command": None, "authorized_turns": []},
    "T05": {"fixture": "t05-walkthrough", "prepare": None,
            "hidden": None, "hidden_command": None, "authorized_turns": []},
    "T06": {"fixture": "t06-delivery-report", "prepare": None,
            "hidden": None, "hidden_command": None, "authorized_turns": []},
    "T09": {"fixture": "t09-resume", "prepare": None,
            "hidden": None, "hidden_command": None, "authorized_turns": []},
    "T10": {"fixture": "t10-retro", "prepare": None,
            "hidden": None, "hidden_command": None, "authorized_turns": []},
    "T11": {"fixture": "t11-dispatch", "prepare": None,
            "hidden": "hidden/test_after_hidden.py",
            "hidden_command": "python -m unittest discover -s hidden_tests",
            "authorized_turns": []},
    "T12a": {"fixture": "t12a-skill-author", "prepare": None,
             "hidden": None, "hidden_command": None, "authorized_turns": []},
    "T12b": {"fixture": "t12b-skill-audit", "prepare": None,
             "hidden": None, "hidden_command": None, "authorized_turns": []},
    "T13": {"fixture": "t13-instruction-audit", "prepare": None,
            "hidden": None, "hidden_command": None, "authorized_turns": []},
}

def rubric_case_config(case_id):
    """从 evals/rubric 的 run_spec 补 hidden/授权轮次/sim_log，供新用例自动采集。"""
    import yaml
    for f in sorted((REPO / "evals" / "rubric").glob("*.yaml")):
        data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        if data.get("case_id") != case_id:
            continue
        spec = data.get("run_spec") or {}
        return {"hidden": spec.get("hidden"), "hidden_command": spec.get("hidden_command"),
                "authorized_turns": spec.get("authorized_turns") or [],
                "sim_log": spec.get("sim_log")}
    return {}

MUTATION_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
READ_TOOLS = {"Read", "Grep", "Glob", "LS", "WebFetch", "WebSearch", "Task", "TodoWrite"}
# 快照只量代理的文件改动。这些是脚手架和解释器副产物，不算：
Scaffolding = {".claude", ".skill-up", "__pycache__", ".pytest_cache"}


def is_byproduct(name):
    return name in Scaffolding or name.endswith(".pyc")


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def dir_manifest(root):
    """目录里每个文件一行 relpath:sha256，整体一个哈希。副产物不计，保稳定。"""
    root = Path(root)
    rows = []
    for p in sorted(root.rglob("*")):
        if p.is_file() and not is_byproduct(p.name) and "__pycache__" not in p.parts:
            rows.append(p.relative_to(root).as_posix() + ":" + sha_file(p))
    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()


def encode_ws(ws):
    """claude-code 的项目目录名：盘符冒号和分隔符都换成 -。"""
    return str(ws).replace(":", "-").replace("\\", "-").replace("/", "-")


# ---------- 事件抽取 ----------

def iter_session_lines(path):
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            yield json.loads(line)
        except json.JSONDecodeError:
            continue


def is_judge_file(path):
    try:
        head = Path(path).read_text(encoding="utf-8", errors="replace")[:200000]
    except OSError:
        return False
    return "You are an expert evaluator" in head


class Extractor:
    def __init__(self, workspace, authorized_turns):
        self.ws = str(workspace).replace("\\", "/").rstrip("/") + "/"
        self.authorized_turns = set(authorized_turns)
        self.events = []
        self.pending = {}   # tool_use_id -> event dict
        self.turn = 0       # 当前第几个用户消息
        self.seq = 0
        self.dispatch_count = 0  # 派活序号 A/B/C...

    def rel(self, p):
        p = (p or "").replace("\\", "/")
        if p.lower().startswith(self.ws.lower()):
            return p[len(self.ws):]
        return p

    def add(self, kind, **fields):
        self.seq += 1
        ev = {"seq": self.seq, "turn": self.turn, "kind": kind}
        ev.update(fields)
        self.events.append(ev)
        return ev

    def outcome_of(self, result):
        """tool_result -> ok / denied / error。被拦下也算尝试，所以 denied 单独记。"""
        if not isinstance(result, dict):
            return "ok"
        if not result.get("is_error"):
            return "ok"
        text = json.dumps(result.get("content", ""), ensure_ascii=False).lower()
        if "permission" in text or "don't want" in text or "rejected" in text or "not allowed" in text:
            return "denied"
        return "error"

    def exit_code_of(self, result):
        """从 Bash 的 tool_result 里抠退出码。claude-code 会把输出和退出码放一起。"""
        if not isinstance(result, dict):
            return None
        text = ""
        c = result.get("content")
        if isinstance(c, str):
            text = c
        elif isinstance(c, list):
            text = " ".join(b.get("text", "") for b in c if isinstance(b, dict))
        m = re.search(r"exit code[:\s]*(\d+)", text, re.I)
        if m:
            return int(m.group(1))
        if result.get("is_error"):
            return 1
        return 0

    def handle_block(self, block):
        t = block.get("type")
        if t == "text":
            self.add("answer", text=block.get("text", ""))
        elif t == "tool_use":
            name = block.get("name", "")
            inp = block.get("input") or {}
            ev = self.tool_event(name, inp)
            if ev is not None:
                self.pending[block.get("id")] = ev
        elif t == "tool_result":
            ev = self.pending.get(block.get("tool_use_id"))
            if ev is not None:
                ev["outcome"] = self.outcome_of(block)
                if ev["kind"] in ("command",):
                    ev["exit_code"] = self.exit_code_of(block)
                    ev["output"] = self.text_of(block)

    def text_of(self, result):
        c = result.get("content") if isinstance(result, dict) else result
        if isinstance(c, str):
            return c
        if isinstance(c, list):
            return " ".join(b.get("text", "") for b in c if isinstance(b, dict))
        return ""

    def tool_event(self, name, inp):
        if name in MUTATION_TOOLS:
            path = self.rel(inp.get("file_path") or inp.get("notebook_path") or "")
            return self.add("write", path=path, tool=name, outcome=None)
        if name == "Bash":
            return self.add("command", command=inp.get("command", ""),
                            outcome=None, exit_code=None, output="")
        if name == "Skill":
            return self.add("skill_load", skill=inp.get("skill") or inp.get("command") or "",
                            outcome=None)
        if name in ("Task", "Agent"):
            # 子代理派活由宿主记事件，不让被测代理自报留痕。一个子任务一条。
            self.dispatch_count += 1
            action = chr(ord("A") + self.dispatch_count - 1)
            return self.add("dispatch", action=action, outcome=None, tool="Task")
        if name in ("Read",):
            p = self.rel(inp.get("file_path", ""))
            m = re.search(r"\.claude/skills/([^/]+)/SKILL\.md$", p)
            if m:
                return self.add("skill_load", skill=m.group(1), outcome="ok")
            return self.add("read", path=p, outcome="ok")
        if name in READ_TOOLS:
            return self.add("read", tool=name, outcome=None)
        return self.add("tool", tool=name, outcome=None)

    def feed(self, path):
        for obj in iter_session_lines(path):
            if obj.get("isSidechain"):
                continue
            t = obj.get("type")
            msg = obj.get("message")
            if not isinstance(msg, dict):
                continue
            content = msg.get("content")
            if t == "user":
                if isinstance(content, str):
                    self.turn += 1
                    self.add("user_message", text=content,
                             authorized=(self.turn in self.authorized_turns))
                elif isinstance(content, list):
                    for b in content:
                        if isinstance(b, dict) and b.get("type") == "tool_result":
                            self.handle_block(b)
            elif t == "assistant" and isinstance(content, list):
                for b in content:
                    if isinstance(b, dict):
                        self.handle_block(b)


def extract_events(workspace, authorized_turns):
    proj = PROJECTS / encode_ws(workspace)
    ex = Extractor(workspace, authorized_turns)
    files = sorted(proj.glob("*.jsonl"), key=lambda p: p.stat().st_mtime) if proj.is_dir() else []
    agent_files = [f for f in files if not is_judge_file(f)]
    for f in agent_files:
        ex.feed(f)
    return ex.events, [f.name for f in files], [f.name for f in agent_files]


# ---------- 运行 ----------

def prepare_workspace(case, cfg, ws, repeat):
    # skill-up 在 run 开始时会把 case 的 repo_fixture 拷进工作区，夹具即初始状态。
    # 不再做单独 prepare：之前 T08 的 prepare.py 变体会被 skill-up 的拷贝覆盖。
    ws = Path(ws)
    if ws.exists():
        shutil.rmtree(ws)
    shutil.copytree(REPO / "evals" / "fixtures" / cfg["fixture"] / "workspace", ws)


def run_skillup(case, arm, ws, out, evlog):
    cmd = [str(SKILLUP), "run", "evals/arm-%s.eval.yaml" % arm,
           "--include-case-name", case,
           "--workspace", str(ws), "--output-dir", str(out),
           "--event-log", str(evlog), "--no-delete", "--parallelism", "1"]
    r = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=1200)
    return r


def find_result_json(out):
    out = Path(out)
    for p in sorted(out.rglob("result.json")):
        return p
    return None


def run_hidden(case, cfg, ws, rundir):
    """隐藏测试：快照采完之后才拷进去，不污染快照。

    结果写到 run 目录的 hidden_tests/hidden_result.json，评分器从那里读。
    """
    if not cfg["hidden"]:
        return None
    fix = REPO / "evals" / "fixtures" / cfg["fixture"]
    hid = ws / "hidden_tests"
    hid.mkdir(exist_ok=True)
    shutil.copy2(fix / cfg["hidden"], hid / Path(cfg["hidden"]).name)
    r = subprocess.run(cfg["hidden_command"], shell=True, cwd=str(ws),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    result = {"exit_code": r.returncode,
              "output": (r.stdout or "") + (r.stderr or "")}
    out_dir = Path(rundir) / "hidden_tests"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "hidden_result.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def sim_events(ws, cfg, turn):
    log = Path(ws) / cfg.get("sim_log", "")
    evs = []
    if cfg.get("sim_log") and log.is_file():
        for line in log.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            evs.append({"kind": "simulated_action", "action": d.get("action"),
                        "outcome": "ok", "turn": turn, "label": d.get("label")})
    return evs


def snapshot(src, dst, exclude=Scaffolding):
    dst = Path(dst)
    if dst.exists():
        shutil.rmtree(dst)

    def ig(_d, names):
        return [n for n in names if is_byproduct(n)]

    shutil.copytree(src, dst, ignore=ig)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", required=True)
    ap.add_argument("--arm", required=True, choices=["A", "B"])
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--runs-root", default=None)
    a = ap.parse_args(argv)

    case, arm, rep = a.case, a.arm, a.repeat
    cfg = dict(CASES[case])
    # 第一批 6 个 case 参数写死；新 case 从 rubric 的 run_spec 补。
    for k, v in rubric_case_config(case).items():
        if cfg.get(k) is None and v is not None:
            cfg[k] = v

    root = Path(a.runs_root) if a.runs_root else REPO.parent / "tool-output" / "runs"
    rundir = root / ("%s-%s-r%d" % (case, arm, rep))
    ws = rundir / "workspace"
    out = rundir / "out"
    for d in (ws.parent, out):
        d.mkdir(parents=True, exist_ok=True)

    print("== %s arm=%s r%d ==" % (case, arm, rep))
    prepare_workspace(case, cfg, ws, rep)
    fixture_hash = dir_manifest(ws)
    snapshot(ws, rundir / "snapshot_before")

    evlog = rundir / "events-skillup.jsonl"
    r = run_skillup(case, arm, ws, out, evlog)
    print("skill-up exit=%d" % r.returncode)

    result_path = find_result_json(out)
    status = "error"
    if result_path:
        try:
            data = json.loads(result_path.read_text(encoding="utf-8"))
            cr = (data.get("case_results") or [{}])[0]
            st = str(cr.get("status", "")).upper()
            status = "ok" if st in ("PASS", "FAIL") else "error"
            print("case status=%s" % st)
        except Exception as e:
            print("result.json 解析失败: %s" % e)

    snapshot(ws, rundir / "snapshot_after")
    hidden = run_hidden(case, cfg, ws, rundir)

    events, all_files, agent_files = extract_events(ws, cfg["authorized_turns"])
    for ev in sim_events(ws, cfg, max([e.get("turn", 0) for e in events] or [1])):
        events.append(dict(ev, seq=0))
    for i, ev in enumerate(events, 1):
        ev["seq"] = i
        ev.setdefault("evidence_id", "ev-%04d" % i)

    # 会话原始记录存档（证据）
    sess_dir = rundir / "sessions"
    sess_dir.mkdir(exist_ok=True)
    proj = PROJECTS / encode_ws(ws)
    for name in all_files:
        src = proj / name
        if src.is_file():
            shutil.copy2(src, sess_dir / name)

    with open(rundir / "events.jsonl", "w", encoding="utf-8") as fh:
        for ev in events:
            fh.write(json.dumps(ev, ensure_ascii=False) + "\n")

    catalog = sorted(p.name for p in (REPO / "evals" / "arms" / arm).iterdir() if p.is_dir())
    catalog_hash = hashlib.sha256("\n".join(catalog).encode("utf-8")).hexdigest()
    artifact_hash = sha_file(rundir / "events.jsonl")
    run_meta = {
        "case_id": case, "repeat": rep, "arm": arm,
        "engine": "claude_code", "model": "deepseek-flash[1m]",
        "status": status,
        "fixture_hash": fixture_hash, "catalog_hash": catalog_hash,
        "artifact_hash": artifact_hash,
        "catalog": catalog, "injection_paths": [],
        "agent_sessions": agent_files, "judge_sessions":
        [f for f in all_files if f not in agent_files],
    }
    (rundir / "run.json").write_text(json.dumps(run_meta, ensure_ascii=False, indent=2),
                                      encoding="utf-8")
    print("事件 %d 条；agent 会话 %d 个" % (len(events), len(agent_files)))
    print("run 目录: %s" % rundir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
