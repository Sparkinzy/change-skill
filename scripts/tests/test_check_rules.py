#!/usr/bin/env python3
'''check_rules.py 的反例自测。一条命令跑完：python scripts/tests/test_check_rules.py

每个坏样本单独一个临时夹具，跑完自动清理。
合法样本 = 最终候选形态（9 active + 1 maintain + 6 legacy + name_cn 一致），exit 0；
坏样本 exit 1 且输出含对应规则码；manifest 坏了 exit 2。
'''
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKER = HERE.parent / 'check_rules.py'

SK = 'candidates/final/skills'
SKILLS = ['mu-goal', 'mu-plan', 'mu-code', 'mu-review', 'mu-ship',
          'mu-handoff', 'mu-danger-guard', 'mu-context-audit', 'mu-skill-maintain']
MAINTAIN = ['mu-skill-maintain']
LEGACY = {'mu-task': ('mu-plan', 'task'), 'mu-rules': ('mu-plan', 'rules'),
          'mu-steps': ('mu-plan', 'steps'), 'mu-dispatch': ('mu-plan', 'dispatch'),
          'mu-check': ('mu-ship', 'inspect'), 'mu-catch-up': ('mu-handoff', 'continue')}

NAME_CN = {'mu-goal': '对目标', 'mu-plan': '写方案', 'mu-code': '边测边写',
           'mu-review': '挑毛病', 'mu-ship': '交付', 'mu-handoff': '交接',
           'mu-danger-guard': '先问一句', 'mu-context-audit': '瘦身',
           'mu-skill-maintain': '养技能'}


def mf(default=None, maintain=None, paths=None, legacy=None, extra=None):
    '''拼 manifest 文本。默认就是合法形态：default 8 + maintain 1 + legacy 9。'''
    default = [s for s in SKILLS if s not in MAINTAIN] if default is None else default
    maintain = MAINTAIN if maintain is None else maintain
    paths = {s: '%s/%s' % (SK, s) for s in SKILLS} if paths is None else paths
    legacy = LEGACY if legacy is None else legacy
    m = {
        'schema_version': 1,
        'profiles': {'default': list(default), 'maintain': list(maintain)},
        'skills': {k: {'path': v, 'name_cn': NAME_CN.get(k, '')} for k, v in paths.items()},
        'legacy': {k: {'to': v[0], 'mode': v[1]} for k, v in legacy.items()},
    }
    if extra:
        m.update(extra)
    return json.dumps(m, ensure_ascii=False, indent=2)


def skill_md(name, body='正文没有链接，也没有旧 id。'):
    cn = NAME_CN.get(name, name)
    return '---\nname: %s\ndescription: %s——测试技能，见到 %s 就用\n---\n\n# %s：%s\n\n%s\n' % (
        name, cn, name, name, cn, body)


def ledger(rows):
    head = ('# 淘汰台账\n\n'
            '| 技能 | 有 eval | 最近 A/B（日期） | 结果 | 状态 | 下一步 |\n'
            '|---|---|---|---|---|---|\n')
    return head + ''.join('| %s | %s | — | — | 保留 | 无 |\n' % (sid, ev)
                           for sid, ev in rows)


def migration(legacy=None):
    legacy = LEGACY if legacy is None else legacy
    head = '# 迁移表\n\n| 旧 id | 新入口 | mode |\n|---|---|---|\n'
    return head + ''.join('| %s | %s | %s |\n' % (k, v[0], v[1]) for k, v in legacy.items())


def base():
    f = {
        'release/manifest.json': mf(),
        'evals/ledger.md': ledger([(s, '有' if s == 'mu-goal' else '无') for s in SKILLS]),
        'README.md': '# 测试仓库\n\n流程：`mu-goal` → `mu-plan` → `mu-code` → `mu-review` → `mu-ship`。\n',
        'AGENTS.md': '# 规则\n\n见 [README](README.md)。\n',
        'evals/README.md': '# 评测\n\n套件放在 `%s/mu-goal/evals/eval.yaml`。\n' % SK,
        'docs/migration-final.md': migration(),
        'docs/iteration-log.md': '# 迭代日志\n\n- 2026-12-08 第一批迁移\n',
        '%s/mu-goal/evals/eval.yaml' % SK: (
            'schema_version: v1alpha1\n'
            'cases:\n'
            '  files:\n'
            '    - evals/cases/c1.yaml\n'
        ),
        '%s/mu-goal/evals/cases/c1.yaml' % SK: (
            'id: c1\n'
            'context:\n'
            '  repo_fixture: evals/fixtures/fx\n'
        ),
        '%s/mu-goal/evals/fixtures/fx/keep.txt' % SK: '夹具\n',
    }
    for s in SKILLS:
        f['%s/%s/SKILL.md' % (SK, s)] = skill_md(s)
    return f


BASE = base()
G = '%s/mu-goal' % SK

passed = 0
fails = []


def build(overrides=None, crlf=False):
    d = Path(tempfile.mkdtemp(prefix='checkrules-'))
    files = dict(BASE)
    for k, v in (overrides or {}).items():
        if v is None:
            files.pop(k, None)
        else:
            files[k] = v
    for rel, content in files.items():
        p = d / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        data = content.replace('\n', '\r\n') if crlf else content
        with open(p, 'w', encoding='utf-8', newline='') as f:
            f.write(data)
    return d


def run_checker(root, extra=()):
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    p = subprocess.run(
        [sys.executable, str(CHECKER), '--root', str(root)] + list(extra),
        capture_output=True, text=True, encoding='utf-8', errors='replace', env=env,
    )
    return p.returncode, (p.stdout or '') + (p.stderr or '')


def case(name, overrides, want_code, want_rule, crlf=False):
    global passed
    d = build(overrides, crlf)
    try:
        rc, out = run_checker(d)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    problems = []
    if rc != want_code:
        problems.append('exit=%d 应为 %d' % (rc, want_code))
    if want_rule and ('[%s]' % want_rule) not in out:
        problems.append('输出里没有 [%s]' % want_rule)
    if 'Traceback' in out:
        problems.append('崩了（有 traceback）')
    if problems:
        fails.append((name, problems, out))
        print('FAIL %s: %s' % (name, '；'.join(problems)))
    else:
        passed += 1
        print('ok   %s' % name)


def main():
    global passed
    # 合法样本：9 active + 1 maintain + 6 legacy
    case('valid_final_lf', {}, 0, None)
    case('valid_final_crlf', {}, 0, None, crlf=True)
    case('valid_with_workspace_and_references', {
        '%s/mu-goal-workspace/iteration-1/benchmark.json' % SK: '{}\n',
        '%s/references/legacy-notes.md' % SK: '# 降级参考\n',
    }, 0, None)

    # E01 manifest 自身
    case('maintain_in_default', {'release/manifest.json': mf(
        default=SKILLS, maintain=MAINTAIN)}, 1, 'E01')
    case('candidate_path_missing', {'release/manifest.json': mf(
        paths={s: ('%s/%s' % (SK, s)) if s != 'mu-handoff' else 'candidates/final/skills/mu-handoff-v2'
               for s in SKILLS})}, 1, 'E01')
    case('manifest_no_default', {'release/manifest.json': mf(default=[])}, 1, 'E01')
    case('legacy_in_profile', {'release/manifest.json': mf(
        default=SKILLS + ['mu-task'])}, 1, 'E01')
    case('bad_schema_version', {'release/manifest.json': json.dumps(
        dict(json.loads(mf()), schema_version=2), ensure_ascii=False)}, 1, 'E01')
    case('legacy_to_missing', {'release/manifest.json': mf(
        legacy=dict(LEGACY, **{'mu-check': ('mu-nope', 'inspect')}))}, 1, 'E01')
    case('skill_in_no_profile', {'release/manifest.json': mf(
        default=[s for s in SKILLS if s not in MAINTAIN and s != 'mu-danger-guard'],
        paths={s: '%s/%s' % (SK, s) for s in SKILLS})}, 1, 'E01')

    # E02 SKILL.md / frontmatter
    case('missing_skill_md', {'%s/SKILL.md' % G: None}, 1, 'E02')
    case('empty_description', {'%s/SKILL.md' % G: (
        '---\nname: mu-goal\ndescription:\n---\n\n# mu-goal\n')}, 1, 'E02')
    case('fake_name_in_body', {'%s/SKILL.md' % G: (
        '---\ndescription: 有描述\n---\n\nname: mu-goal\n正文\n')}, 1, 'E02')
    case('name_case_mismatch', {'%s/SKILL.md' % G: (
        '---\nname: Mu-Goal\ndescription: 有描述\n---\n\n# x\n')}, 1, 'E02')
    case('no_frontmatter', {'%s/SKILL.md' % G: (
        '# mu-goal\n\nname: mu-goal\ndescription: 有描述\n')}, 1, 'E02')
    case('unclosed_frontmatter', {'%s/SKILL.md' % G: (
        '---\nname: mu-goal\ndescription: 有描述\n\n# mu-goal\n')}, 1, 'E02')
    case('bad_dir_name', {
        'release/manifest.json': mf(paths={s: ('%s/mu-Goal' % SK) if s == 'mu-goal' else '%s/%s' % (SK, s)
                                        for s in SKILLS}),
        '%s/mu-Goal/SKILL.md' % SK: skill_md('mu-Goal'),
    }, 1, 'E02')

    # E03 孤儿目录（扫描面 = manifest 路径的父目录，不写死 skills/）
    case('orphan_dir', {'%s/mu-orphan/note.txt' % SK: 'x\n'}, 1, 'E03')
    case('references_with_skill_md', {
        '%s/references/SKILL.md' % SK: '---\nname: r\ndescription: x\n---\n',
    }, 1, 'E03')

    # E04 台账双向
    case('orphan_ledger_row', {'evals/ledger.md': ledger(
        [(s, '无') for s in SKILLS] + [('mu-ghost', '无')])}, 1, 'E04')
    case('ledger_missing_row', {'evals/ledger.md': ledger(
        [(s, '无') for s in SKILLS if s != 'mu-handoff'])}, 1, 'E04')

    # E05 引用完整性
    case('broken_link', {'%s/SKILL.md' % G: (
        '---\nname: mu-goal\ndescription: 有描述\n---\n\n'
        '见 [细则](docs/nope.md)。\n')}, 1, 'E05')
    case('legacy_in_active_body', {'%s/SKILL.md' % G: (
        '---\nname: mu-goal\ndescription: 有描述\n---\n\n'
        'mu-task 已经废弃，用 mu-plan。\n')}, 1, 'E05')
    case('legacy_in_description', {'%s/SKILL.md' % G: (
        '---\nname: mu-goal\ndescription: 替代 mu-rules 用\n---\n\n# x\n')}, 1, 'E05')
    case('unknown_skill_ref', {'%s/SKILL.md' % G: (
        '---\nname: mu-goal\ndescription: 有描述\n---\n\n'
        '下一步 `mu-nope`。\n')}, 1, 'E05')
    case('legacy_in_readme_chain', {'README.md': (
        '# 测试仓库\n\n流程：mu-goal → mu-task → mu-code\n')}, 1, 'E05')
    case('chain_unknown_skill', {'README.md': (
        '# 测试仓库\n\n流程：mu-goal → mu-nope\n')}, 1, 'E05')
    case('fenced_link_ignored', {'%s/SKILL.md' % G: (
        '---\nname: mu-goal\ndescription: 对目标——有描述\n---\n\n'
        '# mu-goal：对目标\n\n```\n见 [细则](docs/nope.md)。\n```\n')}, 0, None)
    case('fenced_legacy_ignored', {'%s/SKILL.md' % G: (
        '---\nname: mu-goal\ndescription: 对目标——有描述\n---\n\n'
        '# mu-goal：对目标\n\n```\nmu-task 已经废弃\n```\n')}, 0, None)
    case('bom_skill_md', {'%s/SKILL.md' % G: (
        '\ufeff---\nname: mu-goal\ndescription: 对目标——有描述\n---\n\n# mu-goal：对目标\n')}, 0, None)
    case('bom_manifest', {'release/manifest.json': '\ufeff' + mf()}, 0, None)

    # E06 评测资产
    case('fixture_escape', {'%s/mu-goal/evals/cases/c1.yaml' % SK: (
        'id: c1\ncontext:\n  repo_fixture: ../../../../outside\n')}, 1, 'E06')
    case('fixture_missing', {'%s/mu-goal/evals/cases/c1.yaml' % SK: (
        'id: c1\ncontext:\n  repo_fixture: evals/fixtures/nope\n')}, 1, 'E06')
    case('case_file_missing', {'%s/mu-goal/evals/eval.yaml' % SK: (
        'schema_version: v1alpha1\ncases:\n  files:\n    - evals/cases/nope.yaml\n')}, 1, 'E06')
    case('eval_yaml_missing', {'%s/mu-goal/evals/eval.yaml' % SK: None}, 1, 'E06')
    case('env_in_package', {'%s/mu-goal/.env' % SK: 'TOKEN=secret\n'}, 1, 'E06')
    case('pem_in_package', {'%s/mu-goal/key.pem' % SK: 'x\n'}, 1, 'E06')
    case('credential_in_package', {'%s/mu-goal/my-credential.json' % SK: '{}\n'}, 1, 'E06')
    case('workspace_in_package', {
        'release/manifest.json': mf(extra={'package': {'include': ['mu-goal-workspace']}}),
        'mu-goal-workspace/run.json': '{}\n',
    }, 1, 'E06')

    # E07 文档路径
    case('doc_missing_path', {'evals/README.md': (
        '# 评测\n\n套件放在 `%s/mu-goal/evals/nope.yaml`。\n' % SK)}, 1, 'E07')

    # E08 旧 id 只许进迁移表和历史日志
    case('legacy_in_ledger_active_row', {'evals/ledger.md': ledger(
        [(s, '无') for s in SKILLS] + [('mu-task', '有')])}, 1, 'E08')
    case('legacy_missing_from_migration', {'docs/migration-final.md': migration(
        {k: v for k, v in LEGACY.items() if k != 'mu-check'})}, 1, 'E08')
    case('migration_doc_missing', {'docs/migration-final.md': None}, 1, 'E08')

    # E09 发布路径合法
    case('path_outside_root', {'release/manifest.json': mf(
        paths={s: ('../outside/%s' % s) if s == 'mu-goal' else '%s/%s' % (SK, s)
               for s in SKILLS})}, 1, 'E09')
    case('two_ids_same_dir', {'release/manifest.json': mf(
        paths={s: ('%s/mu-goal' % SK) if s in ('mu-goal', 'mu-plan') else '%s/%s' % (SK, s)
               for s in SKILLS})}, 1, 'E09')
    case('path_is_workspace', {
        'release/manifest.json': mf(paths={s: ('%s/mu-goal-workspace' % SK) if s == 'mu-goal'
                                        else '%s/%s' % (SK, s) for s in SKILLS}),
        '%s/mu-goal-workspace/SKILL.md' % SK: skill_md('mu-goal'),
    }, 1, 'E09')

    # E10 中文名三处一致
    _m = json.loads(mf())
    for _s in _m['skills']:
        _m['skills'][_s].pop('name_cn', None)
    case('e10_no_name_cn', {'release/manifest.json': json.dumps(_m, ensure_ascii=False)}, 1, 'E10')
    case('e10_desc_mismatch', {'%s/SKILL.md' % G: (
        '---\nname: mu-goal\ndescription: 没有中文名前缀\n---\n\n# mu-goal：对目标\n')}, 1, 'E10')
    case('e10_h1_mismatch', {'%s/SKILL.md' % G: (
        '---\nname: mu-goal\ndescription: 对目标——有描述\n---\n\n# mu-goal：确认目标\n')}, 1, 'E10')

    # E11 入口行数上限（≤60 行；icm 不变量 #2：入口只路由，细节外置）
    case('entry_over_cap', {'%s/SKILL.md' % G: (
        '---\nname: mu-goal\ndescription: 对目标——有描述\n---\n\n'
        '# mu-goal：对目标\n\n' + '\n'.join('- 填充行 %d' % i for i in range(60)) + '\n')}, 1, 'E11')

    case('entry_at_cap', {'%s/SKILL.md' % G: (
        '---\nname: mu-goal\ndescription: 对目标——有描述\n---\n\n'
        '# mu-goal：对目标\n\n' + '\n'.join('- 填充行 %d' % i for i in range(53)) + '\n')}, 0, None)
    # exit 2：检查器自身失效
    case('manifest_not_json', {'release/manifest.json': '{ this is not json'}, 2, None)
    case('manifest_missing', {'release/manifest.json': None}, 2, None)

    # --json 输出
    d = build()
    try:
        rc, out = run_checker(d, ['--json'])
        ok = rc == 0 and json.loads(out).get('ok') is True
    finally:
        shutil.rmtree(d, ignore_errors=True)
    if ok:
        passed += 1
        print('ok   json_output')
    else:
        fails.append(('json_output', ['--json 输出不是 ok:true'], out))
        print('FAIL json_output')

    print('')
    if fails:
        print('--- 失败详情 ---')
        for name, problems, out in fails:
            print('### %s' % name)
            for pr in problems:
                print('  - %s' % pr)
            print('  输出：')
            print('  ' + out.strip().replace('\n', '\n  '))
        print('')
        print('%d passed, %d failed' % (passed, len(fails)))
        return 1
    print('%d passed' % passed)
    return 0


if __name__ == '__main__':
    sys.exit(main())
