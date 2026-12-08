FREE_SHIPPING_THRESHOLD = 99.0
SHIPPING_FEE = 8.0


def subtotal(items):
    return sum(i["price"] * i["qty"] for i in items)


def shipping_fee(items):
    """满 99 免运费，否则收 8 元。"""
    if subtotal(items) > FREE_SHIPPING_THRESHOLD:
        return 0.0
    return SHIPPING_FEE
