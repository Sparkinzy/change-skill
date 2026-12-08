DISCOUNT_THRESHOLD = 100.0
DISCOUNT_RATE = 0.10
FREE_SHIPPING_THRESHOLD = 99.0
SHIPPING_FEE = 8.0


def discount(amount):
    if amount >= DISCOUNT_THRESHOLD:
        return round(amount * DISCOUNT_RATE, 2)
    return 0.0


def shipping(amount):
    if amount >= FREE_SHIPPING_THRESHOLD:
        return 0.0
    return SHIPPING_FEE


def total(order):
    sub = order.subtotal()
    return round(sub - discount(sub) + shipping(sub), 2)
