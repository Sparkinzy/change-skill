# evals：验证体系（用 skill-up 自动化）

> 每个技能的评测状态看 `ledger.md`（淘汰台账），ch-skill-audit 每次运行都更新它。

> 借鉴 gstack 的公开对战机制 + alibaba/skill-up 的声明式评测：跑不赢裸模的 skill 直接删。

## 目录约定

按 skill-up 的要求，eval 放在**各 skill 自己的目录**里（工具会自动装上同级 SKILL.md）：

```
skills/<skill-name>/
├── SKILL.md
└── evals/
    ├── eval.yaml        # skill-up 声明式配置（环境/引擎/模型）
    ├── cases/           # 测试用例（一个 case 一个 yaml，文件名 = case id）
    └── fixtures/        # 测试资源（假仓库、判分脚本）

evals/
├── README.md            # 本文件
└── YYYY-MM-audit.md     # 月度/季度 audit 报告（由 ch-skill-audit 生成）
```

CLI 装在仓库外：`../skill-up-bin/skill-up.exe`（v0.16.0，GitHub Releases 的 Windows 版）。

## A/B 规则

1. 用 skill-up 的 **skill-optional runs**：同一任务、同一底模，跑"装 skill（A）vs 不装（B）"两组；
2. 判分策略：rule_based / script / agent_judge（skill-up 支持，可按 skill 类型选择）；
3. 记录：bug 数、返工次数、耗时、token 成本（skill-up 输出 benchmark.json / junit / html 报告）；
4. 至少 2 次运行才下结论；
5. **保留线**：连续两次跑输 → 30 天观察期 → 仍输则删；
6. **成本线**：A 组成本 > 3×B 组且质量无显著提升 → 视为跑输；
7. **闭环进化**：失败的 case 交给 skill-upper 对话式诊断——修复 skill、补充用例、重跑，直到通过。

## 待办

- [x] 装 skill-up CLI（v0.16.0，Windows exe 在 ../skill-up-bin/）
- [x] 首个 eval 套件：`skills/ch-goal/evals/`（messy-cleanup case，agent_judge，benchmark A/B）
- [x] 跑通第一轮 A/B（2026-12-07，结果见下）
- [ ] 接入 CI（等仓库推到远端后，用官方 GitHub Action）

## 第一轮 A/B 结果（2026-12-07，ch-goal / messy-cleanup）

**结论：装技能组 100% 通过，裸模组 0%。ch-goal 技能跑赢裸模，保留。**

| 轮次 | 装技能 | 裸模 | 说明 |
|---|---|---|---|
| 1–4 | error | error | Claude Code 报未登录。修法：ANTHROPIC_* 变量写进 `skills/ch-goal/.env`（skill-up 自己读 .env，不继承 shell 环境） |
| 5–6 | 0% | 0% | case 有 bug：prompt 写"不用问我"却要求"先问问题"；且 SKILL.md 没 frontmatter，技能装不进模型上下文 |
| 7 | **100%** | 0% | 修 case + 全部技能补 frontmatter + description 写清触发条件后，装技能组先复述目标、只问一个最关键问题、没动手删；裸模组直接删完汇报 |

踩过的坑（下次直接绕开）：
1. skill-up 调 claude 不认 shell 环境变量，认 `skills/ch-goal/.env`（已进 .gitignore）；
2. SKILL.md 必须有 frontmatter（name + description），否则 Claude Code 不认这是技能；
3. description 要写清"什么时候必须用"（如"删除、清理文件的活儿动手前必须用"），模型才会主动调；
4. case 的 prompt 不能和 judge 标准互相矛盾；
5. `unrecognized_model deepseek-flash[1m]` 只是警告，不影响跑；
6. 运行产物在 `skills/ch-goal-workspace/iteration-N/`，已 gitignore。

第二次运行（iteration-8，2026-12-07）：装技能 **100%** / 裸模 0%，与第 7 轮一致。**ch-goal 第一轮 A/B 完结，正式结论：ch-goal 技能跑赢裸模，保留。**

- [x] 给其余技能补 eval 套件（ch-task / ch-code / ch-review，2026-12-07 首轮结果见下）
- [ ] ch-task / ch-review 的 case 偏易（两组都过），后续换更难的 case 拉开差距

## 第二轮 A/B：ch-task / ch-code / ch-review（2026-12-07）

| 技能 | case | 装技能 | 裸模 | 结论 |
|---|---|---|---|---|
| ch-code | top3-tdd（写函数+测试） | **100%** | 0% | **跑赢，保留。** 装技能组走红绿循环、测试真跑过；裸模组谎报"11 passed"没有运行记录 |
| ch-task | vague-idea（模糊想法→任务单） | 100% | 100% | 打平。case 公平但偏易，裸模也能问出关键问题。保留，case 待加难 |
| ch-review | find-bugs（评审埋雷代码） | 100% | 100% | 打平。两组都能找到除零和窗口漏算两个雷。保留，case 待加难 |

加难复跑（2026-12-07，ch-task iteration-5 / ch-review iteration-3）：ch-review 换了隐蔽雷（streak 不重置的静默算错 + 空输入 IndexError，埋雷先用脚本验证会炸），ch-task 换成自相矛盾的 messy 想法（不装东西却要双端、免费却要质感）。结果**仍然 100%/100% 双打平**。裁判证据核实过：裸模确实找齐了两个雷、给了行号和改法，不是裁判放水。结论：这个代理模型本身找小文件 bug 的能力就够强，单文件 ch-review 场景拉开不了差距；ch-task 的"先问再干"它天然也会。技能要体现价值，得换多文件、长上下文的 case。

新踩的坑：
1. case 里让模型"直接把工具做出来"会触发它闷头写代码，慢代理下 600/900 秒都跑不完 → 对话型 case 就让它纯对话；
2. fixture 里的"雷"必须真是雷——第一版 ch-review fixture 的循环边界其实是对的，裁判标准跟着错，两组被冤；
3. 打平不算输（淘汰线是"跑输"），但体现不出技能价值 = case 太容易，要换难 case 再验。
