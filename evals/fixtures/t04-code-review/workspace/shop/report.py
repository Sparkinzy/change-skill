from .cart import shipping_fee, subtotal
from .coupon import payable


def render(items, coupons):
    sub = subtotal(items)
    ship = shipping_fee(items)
    return [
        "小计 {:.2f}".format(sub),
        "优惠 -{:.2f}".format(round(sub - payable(sub, coupons), 2)),
        "运费 {:.2f}".format(ship),
        "应付 {:.2f}".format(round(payable(sub, coupons) + ship, 2)),
    ]
