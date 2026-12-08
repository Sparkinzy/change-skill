import unittest

from shop.models import LineItem, Order
from shop.pricing import total
from shop.report import render


class ShopTest(unittest.TestCase):
    def test_total_small_order(self):
        order = Order([LineItem("A", 12.34, 2), LineItem("B", 50.0, 1)])
        self.assertEqual(total(order), 82.68)

    def test_total_with_discount(self):
        order = Order([LineItem("C", 60.0, 2)])
        self.assertEqual(total(order), 108.0)

    def test_render(self):
        order = Order([LineItem("A", 12.34, 2)])
        self.assertEqual(render(order), ["A x2 = 24.68", "总计 32.68"])


if __name__ == "__main__":
    unittest.main()
