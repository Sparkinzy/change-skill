# evals：验证体系（用 skill-up 自动化）

> 借鉴 gstack 的公开对战机制 + alibaba/skill-up 的声明式评测：跑不赢裸模的 skill 直接删。

## 目录约定

```
evals/
├── README.md            # 本文件
├── <skill-name>/
│   ├── eval.yaml        # skill-up 声明式配置（环境/引擎/模型）
│   └── cases/           # 测试用例（cases/*.yaml，兼容 Anthropic evals.json）
└── YYYY-MM-audit.md     # 月度/季度 audit 报告（由 skill-audit 生成）
```

P1–P3 阶段 fixture 可先以 `task.md` + `baseline.md` 简易形式存放，P4 安装 skill-up 后统一转成 eval.yaml。

## A/B 规则

1. 用 skill-up 的 **skill-optional runs**：同一任务、同一底模，跑"装 skill（A）vs 不装（B）"两组；
2. 判分策略：rule_based / script / agent_judge（skill-up 支持，可按 skill 类型选择）；
3. 记录：bug 数、返工次数、耗时、token 成本（skill-up 输出 benchmark.json / junit / html 报告）；
4. 至少 2 次运行才下结论；
5. **保留线**：连续两次跑输 → 30 天观察期 → 仍输则删；
6. **成本线**：A 组成本 > 3×B 组且质量无显著提升 → 视为跑输；
7. **闭环进化**：失败的 case 交给 skill-upper 对话式诊断——修复 skill、补充用例、重跑，直到通过。

## 待办

- [ ] P4 阶段（第 5 周）：安装 skill-up CLI，转换 fixture 为 eval.yaml，跑首轮 A/B 并接入 CI