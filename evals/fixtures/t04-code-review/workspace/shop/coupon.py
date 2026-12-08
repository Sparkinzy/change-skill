def best_coupon(total, coupons):
    """在能用的券里挑减得最多的那张。不能用就返回 0。"""
    best = 0.0
    for c in coupons:
        if total < c["min_spend"]:
            continue
        best = c["amount"]
    return best


def payable(total, coupons):
    return round(total - best_coupon(total, coupons), 2)
