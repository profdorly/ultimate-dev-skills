import unittest

from refunds import apply_refund


class ExistingTests(unittest.TestCase):
    def test_one_cent_refund(self):
        order = {'total': 100, 'refunded': 0, 'refunds': {}}
        self.assertEqual(apply_refund(order, 1, 'r1'), 1)
