# 最终迁移：15 项合成 9 个入口

> **状态：未采纳。**本映射是第二批重整的设计方案；评测后候选批未过质量门（判定见工作区根目录 SKILL-OPTIMIZATION-RESULT-FINAL.md），现有 15 项入口不变。本文留档。

日期：2026-12-08。目标：日常链只留 8 个入口 + 1 个维护入口。合并只减入口，不减行为。

## 映射表

| 旧 id | 新入口 | mode 名 | 保留的行为 | 为什么这样放 |
|---|---|---|---|---|
| mu-goal | mu-goal | —（独立保留） | 复述目标、只问一个最要紧的问题、用户点头才往下走 | 它是所有入口的共同前置，合并会把它藏进别的模式里，反而更难触发 |
| mu-task | mu-plan | 任务单 | 范围、限制、⚠ 不确定处、验收标准；只交一份不重复 | 计划的最浅一档 |
| mu-rules | mu-plan | 深规划 | 需求矛盾当面说清；细则切块一块块确认；只在复杂时展开 | 计划的中间一档，做成可选模式 |
| mu-steps | mu-plan | 实施段 | 每步改哪里、怎么验证；需求清楚可直接进 | 计划的落地一档 |
| mu-dispatch | mu-plan | 按需派活 | 显式派活不被普通计划吞掉；派活单写目标/验收/文件边界；主代理实测复核而非复述；无子代理能力就明说 | 派活本来就是计划的延伸（派的是计划里的活），放在计划入口最自然 |
| mu-code | mu-code | —（独立保留） | 红绿循环、少写防御代码、不许改现成测试让它过 | 写代码是独立动作，塞进任何模式都会被稀释 |
| mu-review | mu-review | —（独立保留） | 四顶帽子、只报真问题、严重度分级 | 评审是独立动作，和计划/交付都不同源 |
| mu-check | mu-ship | 仅走查 | 真环境走关键路径、报实际观察、不自动修/提交/发布、不强制写交付包 | 走查和交付都是「东西做完之后」的验证动作，同源 |
| mu-ship | mu-ship | 交付 | 改动/实测/风险回退三段；未验不能写成已验；交付≠获准外发 | 同一入口的主模式 |
| mu-catch-up | mu-handoff | 续接 | 只报变化、只列真阻塞、给一个推荐下一步、已解决不当阻塞 | 续接和复盘都是「跨时间接续」，同源 |
| mu-retro | mu-handoff | 复盘 | 显式才追根因提改法、不擅自改根规则、不把普通总结当固化流程 | 同一入口的第二模式 |
| mu-skill-author | mu-skill-maintain | 编写 | 复述确认、模板、重叠检查、测例、日志 | 维护技能库本身的两个动作，同源 |
| mu-skill-audit | mu-skill-maintain | 审计 | 台账、对照、处置建议、缺证据不删、平局不算输 | 同一入口的第二模式 |
| mu-danger-guard | mu-danger-guard | —（独立保留） | 危险动作先停、问一句、批量授权 | 全程常开，合并进任何入口都会让它在别的入口不生效 |
| mu-context-audit | mu-context-audit | —（独立保留） | 先量实际装载和风险、机械化优先、transcript 审计、消融实验 | 单独的审计动作，和日常链无重叠 |

## 独立保留项的判据

三样满足任意一样就独立保留：

1. **全程常开**（`mu-danger-guard`）：藏进某个入口后，别的入口就不生效了；
2. **是所有入口的共同前置**（`mu-goal`）：合进去反而更难被触发；
3. **动作和别的入口不同源**（`mu-code` 写代码、`mu-review` 看代码、`mu-context-audit` 审文本）。

## 合并后砍掉的冗余

- 目标对齐：原来三个规划技能各自走一遍 → 现在只问一遍；
- 同一个歧义：原来三个技能各问一轮 → 现在只问一次；
- 交付/走查：原来两个入口都要求「证据」，各写一套 → 现在共用一套证据口径；
- 续接/复盘：原来两个入口都读迭代日志 → 现在读一次，按模式出不同产出；
- 编写/审计：原来两个入口都查重叠和台账 → 现在共用同一份台账口径。

## 旧 id 怎么处理

旧 id 只作指路，不注册技能目录。

- `release/manifest.json` 的 `legacy` 段把 9 个旧 id 指到新入口，并标出对应 mode；
- `legacy` 里的 id 不许出现在任何 `profiles` 里（检查器会拦）；
- `candidates/final/skills/` 下只有 9 个目录，旧 id 没有目录。

## 怎么回退

回退目标：回到当前 `skills/` 下 15 项的状态。不用改任何 SKILL.md 正文——旧目录都还在。

1. 改 `release/manifest.json`：
   - `profiles.default` 换回 15 项：`mu-goal`、`mu-task`、`mu-rules`、`mu-steps`、`mu-code`、`mu-review`、`mu-check`、`mu-ship`、`mu-catch-up`、`mu-retro`、`mu-dispatch`、`mu-danger-guard`、`mu-context-audit`、`mu-skill-author`、`mu-skill-audit`；
   - `profiles.maintain` 换回 3 项：`mu-skill-author`、`mu-skill-audit`、`mu-context-audit`；
   - `skills` 段每条 `path` 改回 `skills/<id>`；
   - `legacy` 清空成 `{}`；
2. `candidates/final/` 留着不动，它不参与加载；
3. 跑 `python scripts/check_rules.py` 确认全过。

回退是一步的：清单说什么算发布，别的都不算。
