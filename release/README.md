# release/ —— 发布清单契约

> 本文件定义 `manifest.json` 的**唯一格式**。检查器、候选技能、评测夹具三方都按这个格式对齐，不许各自发明字段。

## 为什么要有它

旧检查器把「7 段流程链」写死在正则里，入口一变就失效。重整后入口是清单驱动的：**清单说什么算发布，别的都不算**。

## 文件

```
release/
├── manifest.json      # 当前发布包（唯一真相）
└── README.md          # 本文件
```

## manifest.json 格式

```json
{
  "schema_version": 1,
  "profiles": {
    "default": ["mu-goal", "mu-plan", "..."],
    "maintain": ["mu-skill-maintain"]
  },
  "skills": {
    "mu-goal": { "path": "skills/mu-goal", "name_cn": "对目标" },
    "mu-plan": { "path": "skills/mu-plan", "name_cn": "写方案" }
  },
  "legacy": {
    "mu-task": { "to": "mu-plan", "mode": "task" }
  }
}
```

### 字段含义（全部必填，无默认值）

| 字段 | 类型 | 含义 |
|---|---|---|
| `schema_version` | int | 固定 `1`。改格式必须加 1 |
| `profiles` | object | 安装档 → 该档要装的技能 id 列表。至少要有 `default` |
| `profiles.default` | string[] | 日常档。**这就是「入口数」**，收益门数的是它的长度 |
| `profiles.maintain` | string[] | 维护档。与 `default` 不相交（重叠 E01 拦），按需装 |
| `skills` | object | 技能 id → 源路径。`path` 相对仓库根，必须是目录 |
| `skills[id].path` | string | 技能目录，内含 `SKILL.md` |
| `skills[id].name_cn` | string | 通俗中文名。与 description 前缀、首个 H1 三处一致（E10） |
| `legacy` | object | 旧 id → `{to, mode}`。`to` 必须是 `skills` 里存在的 id |
| `legacy[id].mode` | string | 旧入口对应的模式名，小写短横线。只是指路标签，不注册新技能 |

### 硬约束

1. **`skills` 的键 = 该目录 `SKILL.md` 里 `name:` 的值 = 目录名**，三者大小写精确一致；
2. `profiles` 里出现的每个 id 必须在 `skills` 里；`skills` 里每个 id 必须在至少一个 profile 里；
3. `legacy` 的键**不能**出现在任何 profile 里（旧 id 不是入口）；
4. `legacy[id].to` 必须是 active id；
5. 同一个技能 id 不许指向两个不同 `path`；
6. 任何 `skills/` 下的目录，要么在 `skills` 清单里，要么以 `-workspace` 结尾（评测产物），要么是 `references/`（降级参考，**不许有 `SKILL.md`**）。
7. 每个 active 技能的 `name_cn` 三处一致：`description` 以「中文名——」开头，首个 H1 为「# <id>：<中文名>」（E10）。

## 旧 id 的规矩

- 旧 id 只能出现在 `manifest.json` 的 `legacy` 段、`evals/ledger.md` 历史行、`docs/iteration-log.md`、`docs/handoff-*.md`；
- **不许**出现在 active 技能的正文、`description`、`README.md` 流程链里；
- 显式旧名调用按 `legacy` 映射给等价新名，不悄悄吞掉请求；
- 不为每个旧 id 再注册一个技能目录。

## 检查器怎么用它

`scripts/check-rules.ps1`（→ `scripts/check_rules.py`）只查清单范围内的东西。历史日志、原始评测产物不当作活动引用。

规则码见 `scripts/check_rules.py` 顶部常量表。