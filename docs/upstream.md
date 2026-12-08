# 上游跟踪：四大参照系

> 用途：持续吸收四个参照系的演进，避免自建体系过时。每季度（3/6/9/12 月）过一遍本清单，结果记入 `docs/iteration-log.md`。

## 1. Superpowers（obra/superpowers）

- 地址：https://github.com/obra/superpowers
- 关注点：方法论迭代（规格流程、子代理开发的改进）、新技能模式
- 当前借鉴：`brainstorm` / `plan` / `tdd` / `subagent-dev`（P2 待建）的设计蓝本

| 日期 | 上游变化 | 是否引入 | 说明 |
|---|---|---|---|
| 2026-12-07 | 初始建档 | — | 建仓库基线 |

## 2. gstack（garrytan/gstack）

- 地址：https://github.com/garrytan/gstack
- 关注点：**eval 对战报告与淘汰数据**（他们公开 wins/losses）、guard 规则集、ch-review 面板配置
- 当前借鉴：eval 淘汰机制（`ch-skill-audit`）、ch-danger-guard 规则思路、ch-ship 自带证据（P3 待建）

| 日期 | 上游变化 | 是否引入 | 说明 |
|---|---|---|---|
| 2026-12-07 | 初始建档 | — | 建仓库基线 |

## 3. 土豆姐心法（Lauren Tan, @poteto）

- 来源：提示词心法笔记（26 篇整理稿，本地留存）；留意其新发的 Skills（/reframe、/sharpen 的演进）
- 关注点：新提示词模式、并行多项目的管理技巧
- 当前借鉴：`restate`（先复述）、交接卡（context/）、ch-catch-up、纠正→规则机制

| 日期 | 变化 | 是否引入 | 说明 |
|---|---|---|---|
| 2026-12-07 | 初始建档 | — | 建仓库基线 |

## 4. Matt Pocock（mattpocock/skills）

- 地址：https://github.com/mattpocock/skills
- 关注点：新 skill（尤其 grill 系列、triage）、glossary/ADR 约定的演化
- 当前借鉴：grill 质询（并入 `refine`）、共享语言表、ADR、"小而可组合"设计约束

| 日期 | 上游变化 | 是否引入 | 说明 |
|---|---|---|---|
| 2026-12-07 | 初始建档 | — | 建仓库基线 |

## 5. skill-up（alibaba/skill-up）—— 进化引擎

- 地址：https://github.com/alibaba/skill-up （Apache-2.0）
- 定位：不是方法论参照，而是**评估与进化的执行工具**——`eval.yaml` + `cases/*.yaml` 声明式评测、装/不装 skill 的 A/B 自动对比、skill-upper 对话式闭环（跑评测→诊断失败→修复→重跑）、多引擎与 CI 支持
- 当前借鉴：evals/ 目录的格式规范、ch-skill-audit 的自动化执行方式
- 引入时机：P4（第 5 周）安装 CLI，把首批 fixture 改写成 eval.yaml

| 日期 | 上游变化 | 是否引入 | 说明 |
|---|---|---|---|
| 2026-12-07 | 初始建档 | 部分（格式先行） | evals/ 采用其声明式格式思路 |

---

## 季度评估清单（每次逐项打钩）

- [ ] 逐个浏览四个方法论上游 + skill-up 的 changelog / release / 新 skill 目录
- [ ] 有无值得移植的**方法论**（只移植思路，用自家模板重写）
- [ ] 有无与现有 skill 重叠、可直接替换的上游实现
- [ ] 上游的 eval 数据有没有改变我们对"保留线/成本线"的设定
- [ ] 本仓库 skill 总数是否仍 ≤ 15，触发词是否互斥
- [ ] 结论与决定写入 `docs/iteration-log.md`