# AGENTS.md — 本仓库的 agent 工作规则

任何 agent 在本仓库内工作时，遵守以下规则：

## 1. 先复述，再动手

开始任何非trivial任务前，先用你自己的话复述：
- 你认为的目标是什么；
- 要解决的问题是什么；
- 你打算怎么做（一句话）。

等我确认后再执行。理解有偏差时，偏差即改。

## 2. 给背景，而非指令

- 本仓库的 `context/` 目录存放各工作流的交接卡（背景、目标、完成标准、判断规则）；
- 执行任务前先读对应的交接卡；没有交接卡的工作流，先帮我写一张再干活。

## 3. 改 skill 的规矩

- 新 skill：复制 `templates/skill-template.md`，按模板填写；
- 命名：小写短横线（如 `review`、`danger-guard`）；
- 每个 skill 目录必须包含 `SKILL.md`；重要 skill 附 eval fixture（放 `evals/fixtures/<skill-name>/`）；
- 任何改动在 `docs/iteration-log.md` 记一行（日期 + 改了什么 + 为什么）。

## 4. 经验沉淀

当我纠正你时，主动问一句："这条要不要固化成规则/skill？" 确认后：
- 小规则 → 写进对应 skill 或本文件；
- 完整做法 → 走 skill-author 流程建新 skill。

## 5. 删除的勇气

skill 在 eval 中连续两次跑输裸模：标记 `[观察期]`，30 天无改善即删除。不养僵尸 skill。