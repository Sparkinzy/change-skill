# change（嫦娥）

我自己的个人工作 skill 仓库：小颗粒、可组合、不接管流程，可持续迭代。
仓库地址：https://github.com/Sparkinzy/change-skill
当前版本：**0.4.0**（见 `VERSION` 文件）。

## 六个参照系（迭代时对照）

| 参照 | 借鉴什么 | 跟踪地址 |
|---|---|---|
| **Superpowers**（obra/superpowers） | 流程方法论：规格先行、分块确认、TDD、子代理开发 | https://github.com/obra/superpowers |
| **gstack**（garrytan/gstack） | 质量体系：评审面板、危险命令守卫、PR 自带证据、**eval 淘汰机制** | https://github.com/garrytan/gstack |
| **土豆姐心法**（Lauren Tan, @poteto） | 协作原则：先复述再动手、给背景而非指令、经验沉淀 | 提示词笔记（本地留存） |
| **Matt Pocock**（mattpocock/skills） | 设计约束：小而可改、可组合、grill 质询、共享语言表、ADR | https://github.com/mattpocock/skills |
| **skill-up**（alibaba/skill-up） | 进化引擎：声明式 eval（eval.yaml）、A/B 自动化、skill-upper 闭环进化、CI 回归 | https://github.com/alibaba/skill-up |
| **icm-architect**（arXiv:2603.16021，MIT） | 重构纪律：动文件前先查引用者、入口 ≤60 行细节外置、引文规矩 | arXiv:2603.16021 · 本地克隆 refs/icm-architect（工作区根） |

详细对照与评估清单见 `docs/upstream.md`。

## 目录结构

```
change/
├── AGENTS.md              # agent 进入本仓库的工作规则
├── VERSION                # 版本号（当前 0.4.0）
├── release/
│   ├── manifest.json      # 发布清单：哪些技能算发布（唯一真相）
│   └── README.md          # 清单契约
├── candidates/            # 候选区：final/＝2026-12-09 合并采纳来源（留档）、batch1/＝第一批旧档
├── scripts/
│   └── check_rules.py     # 把能机械化的规则变成检查
├── skills/                # 9 个技能本体，一目录一个；另有 4 个 mu-*-workspace 是 eval 残留目录，不算技能
├── templates/             # 写作模板
│   ├── skill-template.md  # 新 skill 模板
│   └── adr-template.md    # 决策记录模板
├── adr/                   # 架构/设计决策记录
├── evals/                 # 用例、夹具、评分项、评分器、台账
│   ├── README.md
│   ├── ledger.md          # 技能台账：每个技能一行，记评测状态
│   ├── cases/             # 冻结的用例
│   ├── fixtures/          # 夹具（真能跑的最小仓库）
│   ├── rubric/            # 0/1 核对项
│   ├── score/             # 离线评分器 + 反例自测
│   └── arms/              # 隔离运行的两组菜单（A/B）
└── docs/
    ├── upstream.md        # 六参照系跟踪 + 季度评估清单
    ├── iteration-log.md      # 迭代日志（每次改动记一条）
    ├── migration-batch1.md   # 第一批 15→13 映射（被全量合并取代）
    └── migration-final.md    # 15→9 映射（已采纳，含绕过记录）
```

## 干活流程（按顺序）

```
mu-goal → mu-plan → mu-code → mu-review → mu-ship
（对目标）（写方案）（边测边写）（挑毛病）（交付）
```

- 名字 = 产出物：每个技能交出一个东西；
- `mu-plan`（写方案）四个模式：任务单、深规划、实施段、按需派活——按需展开，想法够清楚可直接进实施段；
- `mu-handoff`（交接：续接/复盘）、`mu-context-audit`（瘦身）不在链上，随时用；`mu-danger-guard`（先问一句）全程常开；
- `mu-skill-maintain`（养技能：编写/审计）是维护档，按需装；
- 每个技能文件里也写了"产出物"和"上一步/下一步"，忘顺序就看文件头。

### 用几步？（默认从小开始，不够再升级）

| 活的大小 | 例子 | 走哪几步 |
|---|---|---|
| 小活 | 改 bug、改文案、小调整 | `mu-code`（1 步） |
| 中活 | 加个功能、改一块逻辑 | `mu-goal → mu-plan → mu-code → mu-review → mu-ship`（5 步） |
| 大活 | 新项目、说不清的大方向 | 全链 5 步，`mu-plan` 内展开深规划模式；活多时用按需派活模式 |

走的过程中发现比预想的大 → 升级补步骤；发现比预想的小 → 降级跳步。链是菜单，不是管道。

## 工作规则

见 [AGENTS.md](AGENTS.md)。可机械化的部分由检查器代管，不在这里重复。改完必跑：

```powershell
python scripts/check_rules.py
```

`ALL PASS` + `EXIT=0` 才算完。

## 当前状态

- 版本 0.4.0；15 → 9 入口已落地（2026-12-09，用户拍板「该合并的马上合并」）。入口清单以 `release/manifest.json` 为准，本文不重复列。
- 9 个入口都有通俗中文名，三处一致（manifest `name_cn` ＋ description 前缀 ＋ H1，检查器 E10）：对目标 / 写方案 / 边测边写 / 挑毛病 / 交付 / 交接 / 先问一句 / 瘦身 / 养技能。
- 合并的评测硬门未过仍执行＝用户拍板绕过，行为等价复验已放弃（成本原因）；**合并收益未证实**，「不得宣称合并收益」的约束保留。证据与映射见 `docs/migration-final.md`、`evals/ledger.md`；合并来源留档 `candidates/final/`，第一批映射 `docs/migration-batch1.md` 已被取代。
