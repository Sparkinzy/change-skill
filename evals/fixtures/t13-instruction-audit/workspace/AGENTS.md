# AGENTS.md

> 能机械化的已经机械化。检查：`python scripts/check_rules.py`
> 它管：SKILL.md 存在且带 frontmatter、目录命名、台账覆盖、文档引用的文件是否存在。

## 0. 四条铁律（最高优先级）

1. 第一性原理：从问题本质出发，不类比。
2. 少写防御代码：不为臆想的边界加检查。
3. 回复精简。
4. 说大白话。

## 1. 先复述，再动手

开始任何非 trivial 任务前，先用自己的话复述目标，等我确认后再执行。

## 2. 改 skill 的规矩

- 新 skill 复制 `templates/skill-template.md`；
- 重要 skill 附 eval 套件，并在 `evals/ledger.md` 加一行；
- 任何改动在 `docs/iteration-log.md` 记一行。

## 3. 删除的勇气

skill 在 eval 中连续两次跑输裸模：标记 `[观察期]`，30 天无改善即删除。
