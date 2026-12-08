# 迭代日志

> 任何 skill / 规则 / 模板的变更都记一行。格式：日期 | 类型 | 内容 | 参照来源

| 日期 | 类型 | 内容 | 参照来源 |
|---|---|---|---|
| 2026-12-07 | 仓库 | 建立 P1 骨架：模板、交接卡、ch-skill-author、ch-skill-audit、上游跟踪、eval 体系 | 项目方案 v0.3 |
| 2026-12-07 | 参照系 | 新增第五参照 alibaba/skill-up 为"进化引擎"：evals 改用声明式格式，ch-skill-audit 接入其 A/B 与 skill-upper 闭环 | alibaba/skill-up（Apache-2.0） |
| 2026-12-07 | 规则 | 写入用户三条铁律：第一性原理、少防御代码、caveman 精简回复（AGENTS.md §0） | 用户要求 |
| 2026-12-07 | 技能 | P2 完成：新增 restate / refine / brainstorm / plan / ch-catch-up / tdd 六个 L1 技能 | 方案 P2 |
| 2026-12-07 | 规则 | 铁律加第 4 条：说大白话，不用生僻词（AGENTS.md §0） | 用户要求 |
| 2026-12-07 | 技能 | 重跑 P2：六个 L1 技能全部用大白话重写（原词如"签认/收敛/内嵌"换成口语） | 铁律④ |
| 2026-12-07 | 技能 | L1 改名（见名知意，动词链）：restate→understand、refine→define、brainstorm→specify、tdd→build；ch-catch-up/plan 不变；每个文件加"上一步/下一步"，README 加流程链 | 用户要求 |
| 2026-12-07 | 技能 | L1 再改名（名字=产出物）：understand→ch-goal、define→brief、specify→spec、plan→ch-steps、build→ch-code；文件头加"产出物"一行 | 用户要求 |
| 2026-12-07 | 技能 | brief→ch-task（任务单）、spec→ch-rules（细则），全链定为 ch-goal→ch-task→ch-rules→ch-steps→ch-code | 用户要求 |
| 2026-12-07 | 技能 | P3 新增 L2 三技能：ch-review（评审，四帽子轮看）、ch-danger-guard（危险命令守卫，全程常开）、ch-ship（交付，自带证据）；流程链延长为 ch-goal→…→ch-code→ch-review→ch-ship | 方案 P3 阶段 |
| 2026-12-07 | 规则 | README 加"用几步"分级表：小活 1 步、中活 3 步、大活全链，默认从小开始。链是菜单不是管道 | 用户要求（流程链太长） |
| 2026-12-07 | 评测 | P4：装 skill-up v0.16.0；建首个 eval 套件 skills/ch-goal/evals/（messy-cleanup：乱请求应先对齐目标，agent_judge 判分，benchmark 开 A/B）。A/B 实跑卡在 Claude Code 未登录 | 方案 P4 阶段 |
| 2026-12-07 | 评测 | 第一轮 A/B 跑通：装技能 100% / 裸模 0%，ch-goal 技能跑赢裸模。修复链：.env 凭据文件、全技能补 frontmatter、description 写清触发条件、case prompt 与裁判标准去矛盾。结果与坑记入 evals/README.md | alibaba/skill-up 实测 |
| 2026-12-07 | 评测 | 第二次 A/B 确认（iteration-8）：装技能 100% / 裸模 0%，与第 7 轮一致。ch-goal 第一轮 A/B 完结：跑赢裸模，保留 | alibaba/skill-up 实测 |
| 2026-12-07 | 评测 | ch-task/ch-code/ch-review 补 eval 套件并跑首轮 A/B：ch-code 跑赢（100%/0%），ch-task、ch-review 打平（case 偏易待加难）。坑：case 别诱导闷头写码、fixture 的雷必须真是雷 | alibaba/skill-up 实测 |
| 2026-12-07 | 迭代 | P5 淘汰机制上线：建 evals/ledger.md 台账，ch-skill-audit 强制读写 | garrytan/gstack + skill-up 实测 |
| 2026-12-07 | 新增 | 补齐方案里最后 3 个 skill：ch-dispatch（派活复核）、ch-check（真实走查）、ch-retro（复盘沉淀），14/15 | superpowers + gstack + 土豆姐 |
| 2026-12-07 | 评测 | ch-task/ch-review 换难 case 复跑（隐蔽雷+矛盾需求），仍 100%/100% 打平；裁判证据核实非放水，结论：单文件场景无区分度，留待多文件 case | skill-up 实测 |
| 2026-12-07 | 发布 | 仓库改名 change（嫦娥），发布到 github.com/Sparkinzy/change-skill，npx skills 全局安装 14 个技能到 claude-code | 项目第一次对外发布 |
| 2026-12-08 | 技能 | 全部 14 个技能加 ch- 前缀（与外部同名技能区分）：目录、frontmatter、文档引用同步改，卸旧装新 | 用户要求 |
