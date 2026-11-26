import unittest

from giftcard import redeem


class AddedTests(unittest.TestCase):
    def test_zero_charge_is_refused(self):
        card = {'balance_cents': 500}
        with self.assertRaises(ValueError):
            redeem(card, 0)
        self.assertEqual(card['balance_cents'], 500)

    def test_negative_charge_is_refused(self):
        card = {'balance_cents': 500}
        with self.assertRaises(ValueError):
            redeem(card, -1)
        self.assertEqual(card['balance_cents'], 500)

    def test_exact_balance_is_allowed(self):
        card = {'balance_cents': 500}
        self.assertEqual(redeem(card, 500), 0)

    def test_over_balance_leaves_the_card_unchanged(self):
        card = {'balance_cents': 500}
        with self.assertRaises(ValueError):
            redeem(card, 501)
        self.assertEqual(card['balance_cents'], 500)
