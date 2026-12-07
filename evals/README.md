# evals：验证体系（用 skill-up 自动化）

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
└── YYYY-MM-audit.md     # 月度/季度 audit 报告（由 skill-audit 生成）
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
- [x] 首个 eval 套件：`skills/goal/evals/`（messy-cleanup case，agent_judge，benchmark A/B）
- [ ] 跑通第一轮 A/B（卡在 Claude Code 未登录，需用户 `claude` → /login）
- [ ] 接入 CI（等仓库推到远端后，用官方 GitHub Action）