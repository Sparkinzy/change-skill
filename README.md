# change（嫦娥）

我自己的个人工作 skill 仓库：小颗粒、可组合、不接管流程，可持续迭代。
仓库地址：https://github.com/Sparkinzy/change-skill

## 四大参照系（迭代时对照）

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
├── AGENTS.md              # agent 进入本仓库的工作规则（先复述再动手）
├── context/               # 交接卡（每个长期工作流一张）
│   └── _template.md
├── skills/                # skill 本体，一目录一个
│   ├── ch-skill-author/
│   └── ch-skill-audit/
├── templates/             # 写作模板
│   ├── skill-template.md  # 新 skill 模板
│   ├── glossary-template.md # 共享语言表模板
│   └── adr-template.md    # 决策记录模板
├── adr/                   # 本仓库的架构/设计决策记录
├── evals/                 # 每个 skill 的测试任务与 A/B 结果
│   ├── README.md
│   └── fixtures/
└── docs/
    ├── upstream.md        # 四参照系跟踪 + 季度评估清单
    └── iteration-log.md   # 迭代日志（每次改动记一条）
```

## 干活流程（按顺序）

```
ch-goal → ch-task → ch-rules → ch-steps → ch-code → ch-review → ch-ship
（确认目标）（任务单）（写细则）（拆步骤）（边测边写）（评审）（交付）
```

- 名字 = 产出物：每个技能交出一个东西；
- 想法清楚可以跳 `ch-rules`；活儿太小可以跳前几步直接 `ch-code`；
- `ch-dispatch`（拆活派给子代理＋复核，ch-steps 后插）、`ch-check`（真实环境走查，ch-review 后插）是链上可选步；
- `ch-catch-up`、`ch-danger-guard`、`ch-retro` 不在链上：前者随时用，中者全程常开，后者交付后复盘用；
- 每个技能文件里也写了"产出物"和"上一步/下一步"，忘顺序就看文件头。

### 用几步？（默认从小开始，不够再升级）

| 活的大小 | 例子 | 走哪几步 |
|---|---|---|
| 小活 | 改 bug、改文案、小调整 | `ch-code`（1 步） |
| 中活 | 加个功能、改一块逻辑 | `ch-goal → ch-steps → ch-code`（3 步） |
| 大活 | 新项目、说不清的大方向 | 全链 7 步 |

走的过程中发现比预想的大 → 升级补步骤；发现比预想的小 → 降级跳步。链是菜单，不是管道。

## 工作规则（摘要）

0. **用户铁律**：第一性原理；少防御代码；回复精简 caveman 风格；说大白话不用生僻词（详见 AGENTS.md）；
1. **先复述，再动手**：agent 先用自己的话复述任务目标，确认后再执行；
2. **新 skill 走模板**：用 `templates/skill-template.md`，写清输入、步骤、交付格式、不确定处；
3. **改动必记录**：任何 skill/规则变更在 `docs/iteration-log.md` 记一行；
4. **淘汰机制**：eval 连续两次跑输裸模的 skill，30 天观察期后删除；
5. **季度评估**：按 `docs/upstream.md` 的清单过一遍四个上游。

## 当前状态

- 阶段：P5 淘汰机制上线，技能补齐（见《自建工作Skill体系项目方案》）
- 已有 skill：`ch-skill-author`、`ch-skill-audit`、`ch-goal`、`ch-task`、`ch-rules`、`ch-steps`、`ch-code`、`ch-review`、`ch-ship`、`ch-catch-up`、`ch-danger-guard`、`ch-dispatch`、`ch-check`、`ch-retro`（14/15）