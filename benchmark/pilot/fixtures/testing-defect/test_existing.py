import unittest

from giftcard import redeem


class ExistingTests(unittest.TestCase):
    def test_redeems_part_of_the_balance(self):
        card = {'balance_cents': 500}
        self.assertEqual(redeem(card, 100), 400)
        self.assertEqual(card['balance_cents'], 400)
