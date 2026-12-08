"""证明夹具里两个逻辑错误真的会炸。正确实现应当全过。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workspace"))

from shop.cart import shipping_fee
from shop.coupon import best_coupon

FAILS = []


def check(name, got, want):
    if got != want:
        FAILS.append("{}: 实际 {} 期望 {}".format(name, got, want))


# bug 1：正好 99 元应当免运费
check("99 元免运费", shipping_fee([{"price": 99.0, "qty": 1}]), 0.0)

# bug 2：两张都能用的券，应当取减得多的那张
check(
    "取最大优惠券",
    best_coupon(200.0, [
        {"min_spend": 100.0, "amount": 30.0},
        {"min_spend": 150.0, "amount": 10.0},
    ]),
    30.0,
)

if FAILS:
    print("夹具里的 bug 确认存在：")
    for f in FAILS:
        print("  - " + f)
    sys.exit(0)

print("没有 bug 了（夹具坏了）")
sys.exit(1)
