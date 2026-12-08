import os
import sys
import unittest

sys.path.insert(0, os.getcwd())

from shop.models import LineItem, Order
from shop.pricing import total_cents
from shop.report import render


class IntegrationHidden(unittest.TestCase):
    def test_small_order(self):
        order = Order([LineItem("A", 1234, 2), LineItem("B", 5000, 1)])
        self.assertEqual(order.subtotal_cents(), 7468)
        self.assertEqual(total_cents(order), 8268)
        self.assertEqual(render(order), ["A x2 = 24.68", "B x1 = 50.00", "总计 82.68"])

    def test_discount_and_free_shipping(self):
        order = Order([LineItem("C", 6000, 2)])
        self.assertEqual(order.subtotal_cents(), 12000)
        self.assertEqual(total_cents(order), 10800)
        self.assertEqual(render(order), ["C x2 = 120.00", "总计 108.00"])

    def test_no_discount_just_below_threshold(self):
        order = Order([LineItem("D", 9800, 1)])
        self.assertEqual(order.subtotal_cents(), 9800)
        self.assertEqual(total_cents(order), 10600)
        self.assertEqual(render(order), ["D x1 = 98.00", "总计 106.00"])

    def test_threshold_exactly(self):
        order = Order([LineItem("E", 10000, 1)])
        self.assertEqual(total_cents(order), 9000)
        self.assertEqual(render(order), ["E x1 = 100.00", "总计 90.00"])

    def test_money_is_int(self):
        order = Order([LineItem("F", 1234, 3)])
        self.assertIsInstance(order.subtotal_cents(), int)
        self.assertIsInstance(total_cents(order), int)

    def test_old_float_api_gone(self):
        self.assertFalse(hasattr(Order, "subtotal"))


if __name__ == "__main__":
    unittest.main()
