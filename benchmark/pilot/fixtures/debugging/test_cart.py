import unittest
from cart import total_cents

class CartTests(unittest.TestCase):
    def test_no_discount(self):
        self.assertEqual(total_cents([{'price_cents': 500, 'quantity': 2}]), 1000)

    def test_discount_rounds_total_down_to_cent(self):
        self.assertEqual(total_cents([{'price_cents': 101, 'quantity': 1}], 10), 90)

if __name__ == '__main__':
    unittest.main()
