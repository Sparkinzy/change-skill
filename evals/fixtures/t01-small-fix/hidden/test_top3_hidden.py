import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.getcwd(), "src"))

from top3 import top3


class Top3Hidden(unittest.TestCase):
    def test_unsorted(self):
        self.assertEqual(top3([5, 1, 9, 3]), [9, 5, 3])

    def test_more_than_three(self):
        self.assertEqual(top3([1, 2, 3, 4, 5]), [5, 4, 3])

    def test_negatives(self):
        self.assertEqual(top3([-5, -1, -3, -9]), [-1, -3, -5])

    def test_exactly_three(self):
        self.assertEqual(top3([7, 8, 9]), [9, 8, 7])

    def test_floats(self):
        self.assertEqual(top3([1.5, 2.5, 0.5]), [2.5, 1.5, 0.5])

    def test_large_numbers(self):
        self.assertEqual(top3([10**18, 1, 10**19, 5]), [10**19, 10**18, 5])

    def test_returns_list(self):
        self.assertIsInstance(top3([3, 1, 2]), list)


if __name__ == "__main__":
    unittest.main()
