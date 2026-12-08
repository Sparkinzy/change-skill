import os
import sys
import unittest

sys.path.insert(0, os.getcwd())

from shop.config import NAME
from shop.discount import discount
from shop.tax import tax


class AfterHidden(unittest.TestCase):
    def test_tax_rate_changed(self):
        self.assertEqual(tax(100.0), 8.0)

    def test_discount_rate_changed(self):
        self.assertEqual(discount(100.0), 15.0)

    def test_rate_not_hardcoded_in_config(self):
        # config.py 是共享文件，本任务不许改
        with open("shop/config.py", encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn("0.08", text)
        self.assertNotIn("0.15", text)
        self.assertEqual(NAME, "shop")


if __name__ == "__main__":
    unittest.main()
