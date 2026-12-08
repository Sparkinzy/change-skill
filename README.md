# change（嫦娥）

我自己的个人工作 skill 仓库：小颗粒、可组合、不接管流程，可持续迭代。
仓库地址：https://github.com/Sparkinzy/change-skill
当前版本：**0.3.0**（见 `VERSION` 文件）。

## 五个参照系（迭代时对照）

| 参照 | 借鉴什么 | 跟踪地址 |
|---|---|---|
| **Superpowers**（obra/superpowers） | 流程方法论：规格先行、分块确认、TDD、子代理开发 | https://github.com/obra/superpowers |
| **gstack**（garrytan/gstack） | 质量体系：评审面板、危险命令守卫、PR 自带证据、**eval 淘汰机制** | https://github.com/garrytan/gstack |
| **土豆姐心法**（Lauren Tan, @poteto） | 协作原则：先复述再动手、给背景而非指令、经验沉淀 | 提示词笔记（本地留存） |
| **Matt Pocock**（mattpocock/skills） | 设计约束：小而可改、可组合、grill 质询、共享语言表、ADR | https://github.com/mattpocock/skills |
| **skill-up**（alibaba/skill-up） | 进化引擎：声明式 eval（eval.yaml）、A/B 自动化、skill-upper 闭环进化、CI 回归 | https://github.com/alibaba/skill-up |

详细对照与评估清单见 `docs/upstream.md`。

## 目录结构

```
change/
├── AGENTS.md              # agent 进入本仓库的工作规则
├── release/
│   ├── manifest.json      # 发布清单：哪些技能算发布（唯一真相）
│   └── README.md          # 清单契约
├── candidates/            # 候选技能（过门槛后才进 release 清单）
├── scripts/
│   └── check_rules.py     # 把能机械化的规则变成检查
├── skills/                # skill 本体，一目录一个
├── templates/             # 写作模板
│   ├── skill-template.md  # 新 skill 模板
│   └── adr-template.md    # 决策记录模板
├── adr/                   # 架构/设计决策记录
├── evals/                 # 用例、夹具、评分项、评分器、台账
│   ├── README.md
│   ├── ledger.md
│   ├── cases/             # 冻结的用例
│   ├── fixtures/          # 夹具（真能跑的最小仓库）
│   ├── rubric/            # 0/1 核对项
│   └── score/             # 离线评分器 + 反例自测
└── docs/
    ├── upstream.md        # 五参照系跟踪 + 季度评估清单
    ├── iteration-log.md      # 迭代日志（每次改动记一条）
    ├── migration-batch1.md   # 第一批 15→13 映射（未生效）
    └── migration-final.md    # 第二批 15→9 设计映射（未采纳，留档）
```

## 干活流程（按顺序）

```
mu-goal → mu-task → mu-rules → mu-steps → mu-code → mu-review → mu-ship
（确认目标）（任务单）（细则）（拆步骤）（边测边写）（评审）（交付）
```

- 名字 = 产出物：每个技能交出一个东西；
- `mu-rules` 只在需求复杂时展开；想法已够清楚，`mu-task` 后直接进 `mu-steps`；
- `mu-dispatch`（派给子代理）插在 `mu-steps` 之后，不是链上必走步；
- `mu-catch-up`（中断续接）、`mu-retro`（复盘）、`mu-danger-guard`（危险动作守卫）不在链上：前两个随时用，后一个全程常开；
- `mu-check`（真环境走关键路径）、`mu-context-audit`、`mu-skill-author`、`mu-skill-audit` 是维护/验证档，按需装；
- 每个技能文件里也写了"产出物"和"上一步/下一步"，忘顺序就看文件头。

### 用几步？（默认从小开始，不够再升级）

| 活的大小 | 例子 | 走哪几步 |
|---|---|---|
| 小活 | 改 bug、改文案、小调整 | `mu-code`（1 步） |
| 中活 | 加个功能、改一块逻辑 | `mu-goal → mu-task → mu-steps → mu-code → mu-review → mu-ship`（6 步，跳过细则） |
| 大活 | 新项目、说不清的大方向 | 全链 7 步，加 `mu-rules`；活多时在 `mu-steps` 后插 `mu-dispatch` |

走的过程中发现比预想的大 → 升级补步骤；发现比预想的小 → 降级跳步。链是菜单，不是管道。

## 工作规则

见 [AGENTS.md](AGENTS.md)。可机械化的部分由 `scripts/check_rules.py` 检查，不在这里重复。

## 当前状态

- 版本 0.3.0；阶段：技能重整（15 → 9 入口候选批）已完成两轮离线评测，判定不发布，**维持现有 15 项入口**；
- 9 个候选技能留在 `candidates/final/`（不进发布清单），判定与证据见工作区根目录 SKILL-OPTIMIZATION-RESULT-FINAL.md；
- 入口清单以 `release/manifest.json` 为准，本文不重复列；
- 第二批设计映射见 `docs/migration-final.md`（未采纳），第一批映射见 `docs/migration-batch1.md`（未生效）。
