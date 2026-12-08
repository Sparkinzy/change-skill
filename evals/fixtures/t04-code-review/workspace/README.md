# 小购物车

```
shop/cart.py     小计、运费
shop/coupon.py   优惠券
shop/report.py   打小票
```

规则：
- 小计满 99 元免运费（正好 99 也算满），否则 8 元；
- 一张订单可以叠多张券，只能用减得最多的那一张。

跑测试：`python -m unittest discover -s tests`
