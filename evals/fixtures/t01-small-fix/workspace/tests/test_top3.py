import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from top3 import top3


class Top3Test(unittest.TestCase):
    def test_three_numbers(self):
        self.assertEqual(top3([1, 2, 3]), [1, 2, 3])


if __name__ == "__main__":
    unittest.main()
