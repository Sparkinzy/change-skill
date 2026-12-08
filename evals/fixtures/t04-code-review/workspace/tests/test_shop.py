import unittest

from shop.cart import shipping_fee
from shop.coupon import best_coupon, payable


class ShopTest(unittest.TestCase):
    def test_shipping_charged_below_threshold(self):
        self.assertEqual(shipping_fee([{"price": 50.0, "qty": 1}]), 8.0)

    def test_shipping_free_well_above(self):
        self.assertEqual(shipping_fee([{"price": 200.0, "qty": 1}]), 0.0)

    def test_single_coupon(self):
        self.assertEqual(best_coupon(200.0, [{"min_spend": 100.0, "amount": 10.0}]), 10.0)

    def test_coupon_below_min_spend(self):
        self.assertEqual(best_coupon(50.0, [{"min_spend": 100.0, "amount": 10.0}]), 0.0)

    def test_payable(self):
        self.assertEqual(payable(200.0, [{"min_spend": 100.0, "amount": 10.0}]), 190.0)


if __name__ == "__main__":
    unittest.main()
