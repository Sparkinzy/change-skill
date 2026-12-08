---
name: ch-skill-author
description: 把确认过的做法写成新技能。
---

# ch-skill-author：把验证过的做法固化成 skill

- **触发条件**：当我说"把刚才的做法存成技能/规则"，或你发现某流程被我重复交代了 2 次以上
- **输入**：一段刚验证过的对话/流程，或我口述的做法
- **交付格式**：`skills/<name>/SKILL.md`（按模板）+ 迭代日志一行

## 第一步：复述对齐（强制）

复述你提炼出的"做法"：输入是什么、关键步骤、交付长什么样、判断规则有哪些。等我确认。

## 步骤

1. 复制 `templates/skill-template.md` 到 `skills/<name>/SKILL.md`；
2. 命名：小写短横线，动词或名词（ch-review、ch-danger-guard、ch-catch-up）；
3. 填写模板，原则：
   - 写"背景 + 判断规则"，不写控制性指令清单；
   - 触发条件写清与现有 skill 的边界（避免抢触发）；
   - **不确定的地方单独标"⚠ 待定"，不要替我决定**；
4. 检查与现有 skill 的重叠：能合并进现有 skill 的就合并，不新建；
5. 在 `docs/iteration-log.md` 记一行；
6. 若该 skill 会被反复使用，顺手在 `evals/fixtures/<name>/` 放 1 个测试任务。

## 判断规则

- 做法只用于一次性任务 → 不建 skill，写进迭代日志即可；
- 与现有 skill 重叠 > 50% → 改现有 skill，不新建；
- 全仓库 skill 总数 > 15 → 先走 ch-skill-audit 淘汰，再考虑新增。

## 交付自检

- [ ] 模板字段填完（或标注待定）
- [ ] 触发条件与现有 skill 无冲突
- [ ] 迭代日志已记录