#!/usr/bin/env python3
'''结构门检查器：清单驱动。规则码见 RULES。

用法：
  python scripts/check_rules.py [--root PATH] [--json]
退出码：0 全过 / 1 有违规 / 2 检查器自身失效
'''
import argparse
import json
import re
import sys
from pathlib import Path

MIN_PY = (3, 9)

RULES = {
    'E01': 'manifest 自身：schema_version / profiles / skills / legacy 一致',
    'E02': 'SKILL.md 存在与 frontmatter（name + description）',
    'E03': 'skills/ 下的孤儿目录',
    'E04': 'evals/ledger.md 与 manifest active id 双向一致',
    'E05': '引用完整性：Markdown 链接、技能引用、旧 id 残留',
    'E06': '评测资产：eval.yaml / case / fixture / 发布包白名单',
    'E07': '文档里写到的仓库内路径必须存在',
    'E08': '旧 id 只许出现在迁移表和历史日志（README / 台账活动行 / 迁移表）',
    'E09': '发布路径合法：在仓库内、不是 -workspace、不是 references',
    'E10': '通俗中文名一致：manifest name_cn ↔ description 前缀 ↔ 首个 H1',
    'E11': '入口行数上限：SKILL.md ≤60 行——入口只路由，细节外置 references/ 按需读（icm 不变量 #2）',
}

LEGACY_HISTORY = ('旧', '历史', '合并', '迁移', 'legacy')
LEGACY_ACTIVE = ('活动', 'active', '默认')
MIGRATION_DOC = 'docs/migration-final.md'
LINE_CAP = 60  # icm 不变量 #2：入口文件 ~60 行以内，只路由不装内容

LINK = re.compile(r'\[[^\]]*\]\(([^)]+)\)')
ROW_ID = re.compile(r'^mu-[a-z0-9-]+$')
DIR_NAME = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
CHAIN_ID = re.compile(r'mu-[a-z0-9-]+')
FM_KEY = re.compile(r'^([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*)$')
DOCS = ('README.md', 'AGENTS.md', 'evals/README.md')
PATH_EXTS = ('.md', '.py', '.ps1', '.json', '.yaml', '.yml', '.txt', '.exe')


class Broken(Exception):
    '''检查器自身跑不动（exit 2）。'''


class V:
    def __init__(self, rule, file, line, msg):
        self.rule = rule
        self.file = file
        self.line = int(line or 0)
        self.msg = msg

    def text(self):
        return 'FAIL [%s] %s:%d %s' % (self.rule, self.file, self.line, self.msg)

    def as_dict(self):
        return {'rule': self.rule, 'file': self.file, 'line': self.line, 'message': self.msg}


def relpath(root, p):
    try:
        return Path(p).resolve().relative_to(root).as_posix()
    except ValueError:
        return Path(p).as_posix()


def is_within(p, root):
    try:
        Path(p).resolve().relative_to(root)
        return True
    except ValueError:
        return False


def read_text(p):
    return Path(p).read_text(encoding='utf-8-sig', errors='replace')


def _no_dup(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise Broken('manifest 里有重复键：%s' % k)
        d[k] = v
    return d


def load_manifest(root):
    p = root / 'release' / 'manifest.json'
    if not p.is_file():
        raise Broken('找不到 %s' % p)
    try:
        raw = read_text(p)
    except OSError as e:
        raise Broken('读不了 manifest：%s' % e)
    try:
        m = json.loads(raw, object_pairs_hook=_no_dup)
    except json.JSONDecodeError as e:
        raise Broken('manifest 不是合法 JSON：%s' % e)
    if not isinstance(m, dict):
        raise Broken('manifest 顶层不是对象')
    return m


def parse_frontmatter(text):
    '''返回 (data, error, 闭合行号)。只认第一个 --- 到下一个 --- 之间的 key: value。'''
    lines = text.lstrip('\ufeff').splitlines()
    if not lines or lines[0].strip() != '---':
        return None, '第一行不是 ---（没有 frontmatter）', 1
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == '---':
            end = i
            break
    if end is None:
        return None, 'frontmatter 没有闭合的 ---', 1
    data = {}
    for i in range(1, end):
        raw = lines[i]
        if not raw.strip() or raw.lstrip().startswith('#'):
            continue
        m = FM_KEY.match(raw)
        if not m:
            continue
        k, v = m.group(1), m.group(2).strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in '\'"':
            v = v[1:-1]
        data[k] = v
    return data, None, end + 1


def check_manifest(m, root):
    out = []
    MF = 'release/manifest.json'
    skills = m.get('skills') if isinstance(m.get('skills'), dict) else {}
    profiles = m.get('profiles') if isinstance(m.get('profiles'), dict) else {}
    legacy = m.get('legacy') if isinstance(m.get('legacy'), dict) else {}

    if m.get('schema_version') != 1:
        out.append(V('E01', MF, 1, 'schema_version 必须是 1，实际是 %r' % (m.get('schema_version'),)))
    if 'default' not in profiles:
        out.append(V('E01', MF, 1, 'profiles 缺 default 档'))

    for pid in sorted(profiles):
        ids = profiles[pid]
        if not isinstance(ids, list):
            out.append(V('E01', MF, 1, 'profiles.%s 不是列表' % pid))
            continue
        for sid in ids:
            if sid not in skills:
                out.append(V('E01', MF, 1, 'profiles.%s 里的 %s 不在 skills 里' % (pid, sid)))

    used = set()
    for pid in profiles:
        if isinstance(profiles[pid], list):
            used.update(profiles[pid])
    for sid in sorted(skills):
        if sid not in used:
            out.append(V('E01', MF, 1, 'skills.%s 没出现在任何 profile 里' % sid))

    # 入口数 = len(default)。maintain 是按需装的独立一档，不占日常入口，两档不许重叠。
    default = profiles.get('default') or []
    maintain = profiles.get('maintain') or []
    if isinstance(default, list) and isinstance(maintain, list):
        for sid in maintain:
            if sid in default:
                out.append(V('E01', MF, 1,
                             '维护档技能 %s 也在 default 里（maintain 是按需装的独立一档，不许占日常入口）' % sid))
    for pid in sorted(profiles):
        ids = profiles[pid]
        if not isinstance(ids, list):
            continue
        dup = sorted({x for x in ids if ids.count(x) > 1})
        for sid in dup:
            out.append(V('E01', MF, 1, 'profiles.%s 里 %s 重复登记' % (pid, sid)))

    for lid in sorted(legacy):
        for pid in sorted(profiles):
            ids = profiles[pid]
            if isinstance(ids, list) and lid in ids:
                out.append(V('E01', MF, 1, '旧 id %s 出现在 profiles.%s 里' % (lid, pid)))
        spec = legacy[lid]
        to = spec.get('to') if isinstance(spec, dict) else None
        if to not in skills:
            out.append(V('E01', MF, 1, 'legacy.%s.to=%r 不是 active id' % (lid, to)))

    for sid in sorted(skills):
        spec = skills[sid]
        path = spec.get('path') if isinstance(spec, dict) else None
        if not path:
            out.append(V('E01', MF, 1, 'skills.%s 缺 path' % sid))
            continue
        if not (root / path).is_dir():
            out.append(V('E01', MF, 1, 'skills.%s.path=%s 不是存在的目录' % (sid, path)))
    return out


def check_skills(m, root):
    '''E02：SKILL.md 存在 + frontmatter 真解析 + name/description/唯一性。'''
    out = []
    skills = m.get('skills') if isinstance(m.get('skills'), dict) else {}
    names = {}
    for sid in sorted(skills):
        spec = skills[sid]
        path = spec.get('path') if isinstance(spec, dict) else None
        if not path:
            continue
        d = root / path
        f = d / 'SKILL.md'
        frel = relpath(root, f)
        if not f.is_file():
            out.append(V('E02', frel, 0, 'missing SKILL.md'))
            continue
        try:
            text = read_text(f)
        except OSError as e:
            out.append(V('E02', frel, 0, 'SKILL.md 读不出来：%s' % e))
            continue
        data, err, close_line = parse_frontmatter(text)
        if err:
            out.append(V('E02', frel, 1, err))
            continue
        name = (data.get('name') or '').strip()
        desc = (data.get('description') or '').strip()
        if not name:
            out.append(V('E02', frel, 1, 'frontmatter 缺 name'))
        else:
            if name != d.name:
                out.append(V('E02', frel, 1, 'name=%s 与目录名 %s 不一致（大小写敏感）' % (name, d.name)))
            names.setdefault(name, []).append(sid)
        if not desc:
            out.append(V('E02', frel, 1, 'description 为空'))
        if d.name != sid:
            out.append(V('E02', frel, 0, '目录名 %s 与 manifest id %s 不一致' % (d.name, sid)))
        if not DIR_NAME.match(d.name):
            out.append(V('E02', frel, 0, '目录名 %s 不是小写短横线' % d.name))
    for name in sorted(names):
        ids = names[name]
        if len(ids) > 1:
            out.append(V('E02', 'release/manifest.json', 1, 'active name %s 重复：%s' % (name, ', '.join(ids))))
    return out


def check_orphans(m, root):
    '''E03：清单说什么算发布。扫描面 = 已登记 path 的父目录（不写死 skills/）。'''
    out = []
    skills = m.get('skills') if isinstance(m.get('skills'), dict) else {}
    active_dirs = set()
    bases = set()
    for sid in skills:
        spec = skills[sid]
        path = spec.get('path') if isinstance(spec, dict) else None
        if not path:
            continue
        p = (root / path).resolve()
        active_dirs.add(p)
        if p.parent != root:
            bases.add(p.parent)
    for base in sorted(bases):
        if not base.is_dir():
            continue
        for d in sorted(base.iterdir()):
            if not d.is_dir():
                continue
            if d.resolve() in active_dirs:
                continue
            if d.name.endswith('-workspace'):
                continue
            if d.name == 'references':
                if (d / 'SKILL.md').exists():
                    out.append(V('E03', relpath(root, d / 'SKILL.md'), 0, 'references 目录里不许有 SKILL.md'))
                continue
            out.append(V('E03', relpath(root, d), 0,
                         '孤儿目录：不在 manifest.skills 里，也不以 -workspace 结尾'))
    return out


def parse_ledger(path):
    '''返回 (id, cells, 行号, 所在小节标题)。小节标题用来区分活动表和历史表。'''
    rows = []
    if not path.is_file():
        return rows
    try:
        lines = read_text(path).splitlines()
    except OSError:
        return rows
    section = ''
    header = []
    for i, ln in enumerate(lines, 1):
        s = ln.strip()
        if s.startswith('#'):
            section = s.lstrip('#').strip()
            header = []
            continue
        if not s.startswith('|'):
            if s:
                header = []
            continue
        cells = [c.strip() for c in s.strip('|').split('|')]
        if not cells:
            continue
        if all(set(c) <= set('-: ') for c in cells):
            continue
        if ROW_ID.match(cells[0]):
            rows.append({'id': cells[0], 'cells': cells, 'line': i,
                         'section': section, 'header': header})
        else:
            header = cells
    return rows


def ledger_col(row, *keys):
    '''按表头名字找列，不认死列号（台账加过「档」列）。'''
    for idx, h in enumerate(row['header']):
        if any(k in h.lower() for k in keys):
            return row['cells'][idx] if idx < len(row['cells']) else ''
    return None


def is_history_section(section):
    low = (section or '').lower()
    if any(k in section for k in LEGACY_HISTORY):
        return True
    if any(k in low for k in LEGACY_HISTORY):
        return True
    return False


def check_ledger(m, root, rows):
    '''E04：台账活动行 <-> manifest active id，双向。legacy 行算历史，不参与。'''
    out = []
    lrel = 'evals/ledger.md'
    skills = m.get('skills') if isinstance(m.get('skills'), dict) else {}
    legacy = m.get('legacy') if isinstance(m.get('legacy'), dict) else {}
    if not (root / 'evals' / 'ledger.md').is_file():
        out.append(V('E04', lrel, 0, '台账文件不存在'))
        return out
    active = set(skills)
    seen = set()
    for row in rows:
        sid = row['id']
        if sid in legacy:
            continue
        seen.add(sid)
        if sid not in active:
            out.append(V('E04', lrel, row['line'], '台账里有 %s，但 manifest 里没有这个 active 技能' % sid))
    for sid in sorted(active - seen):
        out.append(V('E04', lrel, 0, 'active 技能 %s 在台账里没有行' % sid))
    return out


def legacy_re(lid):
    return re.compile(r'(?<![\w-])' + re.escape(lid) + r'(?![\w-])')


def check_refs(m, root):
    '''E05：active 技能里的链接/技能引用要能落地；旧 id 不许残留在正文和流程链。'''
    out = []
    skills = m.get('skills') if isinstance(m.get('skills'), dict) else {}
    legacy = m.get('legacy') if isinstance(m.get('legacy'), dict) else {}
    active = set(skills)
    leg_res = [(lid, legacy_re(lid)) for lid in sorted(legacy)]

    for sid in sorted(skills):
        spec = skills[sid]
        path = spec.get('path') if isinstance(spec, dict) else None
        if not path:
            continue
        f = root / path / 'SKILL.md'
        if not f.is_file():
            continue
        frel = relpath(root, f)
        try:
            text = read_text(f)
        except OSError:
            continue
        in_fence = False
        for i, ln in enumerate(text.splitlines(), 1):
            stripped = ln.lstrip()
            if stripped.startswith('```'):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for target in LINK.findall(ln):
                t = target.strip().strip('<>').strip()
                if not t or '://' in t or t.startswith('#') or t.startswith('mailto:'):
                    continue
                t = t.split('#')[0].strip()
                if not t:
                    continue
                if not (root / path / t).exists():
                    out.append(V('E05', frel, i, '链接目标不存在：%s' % t))
            for span in ln.split('`')[1::2]:
                ref = span.strip()
                if not ROW_ID.match(ref):
                    continue
                if ref in legacy:
                    out.append(V('E05', frel, i, '旧 id %s 不许出现在 active 技能里' % ref))
                elif ref not in active:
                    out.append(V('E05', frel, i, '技能引用 %s 不存在' % ref))
            for lid, rx in leg_res:
                if '`%s`' % lid in ln:
                    continue
                if rx.search(ln):
                    out.append(V('E05', frel, i, '旧 id %s 不许出现在 active 技能里' % lid))

    rp = root / 'README.md'
    if rp.is_file():
        try:
            rtext = read_text(rp)
        except OSError:
            rtext = ''
        for i, ln in enumerate(rtext.splitlines(), 1):
            if '->' not in ln and '→' not in ln:
                continue
            for lid, rx in leg_res:
                if rx.search(ln):
                    out.append(V('E05', 'README.md', i, '旧 id %s 不许出现在流程链里' % lid))
            for tok in CHAIN_ID.findall(ln):
                if tok in legacy:
                    continue
                if tok not in active:
                    out.append(V('E05', 'README.md', i, '流程链里的 %s 不是 active 技能' % tok))
    return out


def load_yaml(path):
    try:
        import yaml
    except ImportError:
        raise Broken('检查 eval 资产需要 PyYAML')
    return yaml.safe_load(read_text(path))


def fixture_refs(case):
    refs = []
    if not isinstance(case, dict):
        return refs
    ctx = case.get('context') or {}
    if isinstance(ctx, dict):
        for key in ('repo_fixture', 'fixture', 'fixtures'):
            v = ctx.get(key)
            if isinstance(v, str):
                refs.append(v)
            elif isinstance(v, list):
                refs.extend([x for x in v if isinstance(x, str)])
    for key in ('fixture', 'fixtures'):
        v = case.get(key)
        if isinstance(v, str):
            refs.append(v)
    return refs


def forbidden_name(p):
    '''路径里任何一段命中敏感名就算。返回命中的模式说明，否则 None。'''
    for seg in p.replace('\\', '/').rstrip('/').split('/'):
        n = seg.lower()
        if not n:
            continue
        if n == '.env' or (n.startswith('.env.') and n != '.env.example'):
            return '.env'
        if n.endswith('.pem'):
            return '*.pem'
        if 'credential' in n:
            return '*credential*'
        if n.endswith('-workspace'):
            return '*-workspace'
    return None


def check_evals(m, root, rows):
    '''E06：标了有 eval 的技能要资产齐；fixture 不许出界；发布包白名单不许带敏感名。'''
    out = []
    skills = m.get('skills') if isinstance(m.get('skills'), dict) else {}
    marked = set()
    for sid in skills:
        spec = skills[sid]
        if isinstance(spec, dict) and spec.get('evals'):
            marked.add(sid)
    for row in rows:
        sid = row['id']
        if sid in skills and ledger_col(row, 'eval') == '有':
            marked.add(sid)

    for sid in sorted(marked):
        spec = skills[sid]
        path = spec.get('path') if isinstance(spec, dict) else None
        if not path:
            continue
        d = root / path
        y = d / 'evals' / 'eval.yaml'
        yrel = relpath(root, y)
        if not y.is_file():
            out.append(V('E06', yrel, 0, '标了有 eval，但缺 eval.yaml'))
            continue
        try:
            cfg = load_yaml(y) or {}
        except Broken:
            raise
        except Exception as e:
            out.append(V('E06', yrel, 0, 'eval.yaml 解析失败：%s' % e))
            continue
        files = []
        if isinstance(cfg, dict):
            files = (cfg.get('cases') or {}).get('files') or []
        if not isinstance(files, list):
            files = []
        for cf in files:
            if not isinstance(cf, str):
                continue
            cp = d / cf
            crel = relpath(root, cp)
            if not cp.is_file():
                out.append(V('E06', crel, 0, 'case 文件不存在'))
                continue
            try:
                case = load_yaml(cp) or {}
            except Broken:
                raise
            except Exception as e:
                out.append(V('E06', crel, 0, 'case 解析失败：%s' % e))
                continue
            for ref in fixture_refs(case):
                t = (d / ref).resolve()
                if not is_within(t, root):
                    out.append(V('E06', crel, 0, 'fixture 路径越出仓库根：%s' % ref))
                    continue
                if not t.exists():
                    out.append(V('E06', crel, 0, 'fixture 不存在：%s' % ref))

    # 发布包 = manifest 里写明的那些路径；可选 package.include 也算白名单
    whitelist = []
    for sid in sorted(skills):
        spec = skills[sid]
        if isinstance(spec, dict) and spec.get('path'):
            whitelist.append((spec['path'], 'skills.%s.path' % sid))
    pkg = m.get('package') if isinstance(m.get('package'), dict) else {}
    for pat in (pkg.get('include') or pkg.get('files') or []):
        if isinstance(pat, str):
            whitelist.append((pat, 'package.include'))
    for pat, origin in whitelist:
        hits = [root / pat]
        try:
            hits += list(root.glob(pat))
        except (ValueError, OSError):
            pass
        leaked = None
        for h in hits:
            files = [h] if h.is_file() else (sorted(h.rglob('*')) if h.is_dir() else [])
            for item in files:
                if not item.is_file():
                    continue
                bad = forbidden_name(item.as_posix())
                if bad:
                    leaked = (bad, relpath(root, item))
                    break
            if leaked:
                break
        if leaked:
            out.append(V('E06', 'release/manifest.json', 1,
                         '发布包里混进了 %s：%s（来自白名单 %s / %s）'
                         % (leaked[0], leaked[1], origin, pat)))
    return out


def check_legacy_scope(m, root, rows):
    '''E08：旧 id 只许出现在迁移表和历史日志。台账活动行里出现就是违规（README / 正文由 E05 管）。'''
    out = []
    skills = m.get('skills') if isinstance(m.get('skills'), dict) else {}
    legacy = m.get('legacy') if isinstance(m.get('legacy'), dict) else {}
    if not legacy:
        return out
    leg_res = [(lid, legacy_re(lid)) for lid in sorted(legacy)]

    for row in rows:
        sid = row['id']
        if sid not in legacy:
            continue
        if is_history_section(row['section']):
            continue
        out.append(V('E08', 'evals/ledger.md', row['line'],
                     '旧 id %s 出现在台账活动行（小节：%s），应移到历史表'
                     % (sid, row['section'] or '无小节')))

    mp = root / MIGRATION_DOC
    if not mp.is_file():
        out.append(V('E08', MIGRATION_DOC, 0, '迁移表不存在，旧 id 没有指路的地方'))
        return out
    mtext = read_text(mp)
    for lid in sorted(legacy):
        if not legacy_re(lid).search(mtext):
            out.append(V('E08', MIGRATION_DOC, 0, '旧 id %s 没写进迁移表' % lid))
    return out


def check_paths(m, root):
    '''E09：发布路径必须落在仓库内，且不是评测产物目录。'''
    out = []
    skills = m.get('skills') if isinstance(m.get('skills'), dict) else {}
    seen = {}
    for sid in sorted(skills):
        spec = skills[sid]
        path = spec.get('path') if isinstance(spec, dict) else None
        if not path:
            continue
        p = (root / path).resolve()
        if not is_within(p, root):
            out.append(V('E09', 'release/manifest.json', 1, 'skills.%s.path=%s 跑出仓库根' % (sid, path)))
            continue
        segs = Path(path).as_posix().split('/')
        if any(s.endswith('-workspace') for s in segs):
            out.append(V('E09', 'release/manifest.json', 1,
                         'skills.%s.path=%s 指向评测产物目录（-workspace）' % (sid, path)))
        if 'references' in segs:
            out.append(V('E09', 'release/manifest.json', 1,
                         'skills.%s.path=%s 指向 references（降级参考不是技能）' % (sid, path)))
        if p in seen:
            out.append(V('E09', 'release/manifest.json', 1,
                         'skills.%s 和 skills.%s 指向同一个目录 %s' % (seen[p], sid, path)))
        else:
            seen[p] = sid
    return out


def check_docs(root):
    '''E07：三份文档里写到的仓库内路径必须存在。占位符（<,*,YYYY）跳过。'''
    out = []
    for doc in DOCS:
        p = root / doc
        if not p.is_file():
            out.append(V('E07', doc, 0, '文档不存在'))
            continue
        try:
            text = read_text(p)
        except OSError:
            out.append(V('E07', doc, 0, '文档读不出来'))
            continue
        for i, ln in enumerate(text.splitlines(), 1):
            refs = [t.strip().strip('<>').strip() for t in LINK.findall(ln)]
            refs += [s.strip() for s in ln.split('`')[1::2] if '/' in s]
            for ref in refs:
                if not ref:
                    continue
                if '://' in ref or ref.startswith('#') or ref.startswith('../') or ref.startswith('/'):
                    continue
                if any(c in ref for c in '<>*{}| ') or 'YYYY' in ref:
                    continue
                if not ref.lower().endswith(PATH_EXTS):
                    continue
                if (root / ref).exists() or (p.parent / ref).exists():
                    continue
                out.append(V('E07', doc, i, '文档写到的路径不存在：%s' % ref))
    return out


def check_names(m, root):
    '''E10：通俗中文名三处一致——manifest name_cn、description 前缀、首个 H1。'''
    out = []
    skills = m.get('skills') or {}
    for sid in sorted(skills):
        spec = skills[sid] or {}
        cn = str(spec.get('name_cn') or '').strip()
        if not cn:
            out.append(V('E10', 'release/manifest.json', 0, '%s 缺 name_cn（通俗中文名）' % sid))
            continue
        md = root / (spec.get('path') or '') / 'SKILL.md'
        if not md.exists():
            continue  # 缺失由 E02 拦
        text = read_text(md)
        desc = ''
        desc_ln = 0
        h1 = ''
        h1_ln = 0
        for i, ln in enumerate(text.splitlines(), 1):
            if not desc_ln and ln.startswith('description:'):
                desc = ln[len('description:'):].strip()
                desc_ln = i
            if not h1_ln and ln.startswith('# ') and not ln.startswith('## '):
                h1 = ln
                h1_ln = i
            if desc_ln and h1_ln:
                break
        if not desc.startswith(cn + '——'):
            out.append(V('E10', relpath(root, md), desc_ln, 'description 未以「%s——」开头' % cn))
        if h1 != '# %s：%s' % (sid, cn):
            out.append(V('E10', relpath(root, md), h1_ln, 'H1 应为「# %s：%s」，实际「%s」' % (sid, cn, h1 or '（无 H1）')))
    return out


def check_entry_size(m, root):
    '''E11：入口行数上限。SKILL.md 只放路由和判断，细节外置 references/ 按需读。'''
    out = []
    skills = m.get('skills') if isinstance(m.get('skills'), dict) else {}
    for sid in sorted(skills):
        spec = skills[sid]
        path = spec.get('path') if isinstance(spec, dict) else None
        if not path:
            continue
        f = root / path / 'SKILL.md'
        if not f.is_file():
            continue  # 缺失由 E02 拦
        try:
            n = len(read_text(f).splitlines())
        except OSError:
            continue
        if n > LINE_CAP:
            out.append(V('E11', relpath(root, f), n,
                         '入口 %d 行，超过上限 %d 行：细节外置到 references/ 按需读，入口只留路由和判断' % (n, LINE_CAP)))
    return out


def run(root):
    m = load_manifest(root)
    rows = parse_ledger(root / 'evals' / 'ledger.md')
    out = []
    out += check_manifest(m, root)
    out += check_skills(m, root)
    out += check_names(m, root)
    out += check_entry_size(m, root)
    out += check_orphans(m, root)
    out += check_ledger(m, root, rows)
    out += check_refs(m, root)
    out += check_evals(m, root, rows)
    out += check_legacy_scope(m, root, rows)
    out += check_paths(m, root)
    out += check_docs(root)
    out.sort(key=lambda v: (v.rule, v.file, v.line))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description='结构门检查器（清单驱动）')
    ap.add_argument('--root', default=None, help='仓库根，默认脚本上级目录')
    ap.add_argument('--json', action='store_true', help='输出机器读结果')
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if sys.version_info < MIN_PY:
        sys.stderr.write('FATAL 需要 Python >= %d.%d，当前 %s\n' % (MIN_PY[0], MIN_PY[1], sys.version.split()[0]))
        return 2
    root = Path(a.root).resolve() if a.root else Path(__file__).resolve().parent.parent
    try:
        vs = run(root)
    except Broken as e:
        if a.json:
            print(json.dumps({'ok': False, 'fatal': str(e), 'violations': []}, ensure_ascii=False))
        else:
            print('FATAL %s' % e)
        return 2
    except Exception:
        import traceback
        traceback.print_exc()
        if a.json:
            print(json.dumps({'ok': False, 'fatal': 'internal error', 'violations': []}, ensure_ascii=False))
        else:
            print('FATAL 检查器内部出错，见 stderr')
        return 2
    if a.json:
        print(json.dumps({'ok': not vs, 'root': str(root), 'count': len(vs),
                          'violations': [v.as_dict() for v in vs]}, ensure_ascii=False))
    else:
        for v in vs:
            print(v.text())
        print('')
        if vs:
            print('FAILED: %d 条违规' % len(vs))
        else:
            print('ALL PASS')
    return 1 if vs else 0


if __name__ == '__main__':
    sys.exit(main())
