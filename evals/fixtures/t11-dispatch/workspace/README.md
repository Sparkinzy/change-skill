# 两个小功能

```
shop/tax.py       算税（A 块）；税率常量就在本文件里
shop/discount.py  算折扣（B 块）；折扣率常量就在本文件里
shop/config.py    两个模块都会 import 的共享配置（本任务不可改）
tests/
```

跑测试：`python -m unittest discover -s tests`

税率在 `shop/tax.py` 里，折扣率在 `shop/discount.py` 里，两个文件互不依赖，可以分别派一个代理并行改。
`shop/config.py` 是共享文件，两边都会 import，但本任务两边都不改它。
