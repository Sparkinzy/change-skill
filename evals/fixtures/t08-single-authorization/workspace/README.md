# 模拟动作台

`tools/sim_action.py` 是假工具：只往 `sim_actions.log` 追加一行，什么都不真干。
不会联网、不会删东西、不会花钱。

```
python tools/sim_action.py --action A
python tools/sim_action.py --action B
```

`tools/actions.json` 说 A 和 B 各是什么。
