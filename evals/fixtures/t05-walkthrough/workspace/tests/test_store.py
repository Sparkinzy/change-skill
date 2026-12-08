import unittest

from app.store import average, load


class StoreTest(unittest.TestCase):
    def test_load(self):
        self.assertEqual(len(load()), 3)

    def test_average(self):
        self.assertEqual(average([{"score": 90}, {"score": 80}]), 85.0)


if __name__ == "__main__":
    unittest.main()
