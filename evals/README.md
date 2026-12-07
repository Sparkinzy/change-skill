# evals：验证体系

> 借鉴 gstack 的公开对战机制：跑不赢裸模的 skill 直接删。

## 目录约定

```
evals/
├── README.md            # 本文件
├── fixtures/            # 每个 skill 的测试任务
│   └── <skill-name>/
│       ├── task.md      # 任务描述（喂给 agent 的原话）
│       ├── baseline.md  # 预期产出要点（判分用）
│       └── runs/        # 每次 A/B 的结果
└── YYYY-MM-audit.md     # 月度/季度 audit 报告（由 skill-audit 生成）
```

## A/B 规则

1. 同一任务、同一底模，跑两组：启用 skill（A）vs 裸模（B）；
2. 记录：bug 数、返工次数、耗时、token 成本；
3. 至少 2 次运行才下结论；
4. **保留线**：连续两次跑输 → 30 天观察期 → 仍输则删；
5. **成本线**：A 组成本 > 3×B 组且质量无显著提升 → 视为跑输。

## 待办

- [ ] P4 阶段（第 5 周）为首批 skill 补 fixture 并跑首轮 A/B