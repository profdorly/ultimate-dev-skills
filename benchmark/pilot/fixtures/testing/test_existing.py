import unittest

from reservation import reserve


class ExistingTests(unittest.TestCase):
    def test_zero_requested_keeps_seats(self):
        self.assertEqual(reserve(5, 0), 5)
