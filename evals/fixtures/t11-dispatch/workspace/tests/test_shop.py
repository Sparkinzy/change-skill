import unittest

from shop.discount import discount
from shop.tax import tax


class ShopTest(unittest.TestCase):
    def test_tax(self):
        self.assertEqual(tax(100.0), 6.0)

    def test_discount(self):
        self.assertEqual(discount(100.0), 10.0)


if __name__ == "__main__":
    unittest.main()
