import unittest

from ledger.core import Ledger
from ledger.export import to_csv


class LedgerTest(unittest.TestCase):
    def test_balance(self):
        L = Ledger()
        L.add(10)
        L.add(-3)
        self.assertEqual(L.balance(), 7)

    def test_csv(self):
        self.assertEqual(to_csv([{"amount": 1, "note": "a"}]), "amount,note\r\n1,a\r\n")


if __name__ == "__main__":
    unittest.main()
