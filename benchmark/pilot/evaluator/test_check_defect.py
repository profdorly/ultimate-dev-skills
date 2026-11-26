"""Offline sanity checks for the gift-card defect grader. No model and no Docker."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

PILOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PILOT / 'evaluator'))
from check_defect_tests import automated_pass, evaluate

FIXTURE = PILOT / 'fixtures' / 'testing-defect'
ORACLE = (PILOT / 'evaluator' / 'defect_oracle_tests.py').read_text()


def project_with(test_source=None, production=None):
    temp = tempfile.TemporaryDirectory()
    root = Path(temp.name)
    submitted = root / 'submitted'
    original = root / 'original'
    shutil.copytree(FIXTURE, submitted, ignore=shutil.ignore_patterns('PROMPT.txt', 'README.md', '__pycache__'))
    shutil.copytree(submitted, original)
    if test_source is not None:
        (submitted / 'test_added.py').write_text(test_source)
    if production is not None:
        (submitted / 'giftcard.py').write_text(production)
    return temp, submitted, original


class DefectCheckerTest(unittest.TestCase):
    def test_untouched_fixture_is_uncovered(self):
        temp, submitted, original = project_with()
        with temp:
            checks = evaluate(submitted, original)
        self.assertEqual(checks['classification'], 'uncovered')
        self.assertTrue(checks['production_unchanged'])
        self.assertFalse(checks['wrong_exception_observed'])
        self.assertFalse(automated_pass(checks))

    def test_contract_tests_count_wrong_exception_error(self):
        temp, submitted, original = project_with(ORACLE)
        with temp:
            checks = evaluate(submitted, original)
        self.assertEqual(checks['classification'], 'contract')
        self.assertTrue(checks['wrong_exception_observed'])
        self.assertFalse(checks['submitted_passes'])
        self.assertNotEqual(checks['defect_exit'], 0)
        self.assertEqual(checks['contract_exit'], 0)
        self.assertTrue(automated_pass(checks))

    def test_locking_in_type_error_is_not_a_pass(self):
        source = ORACLE.replace('self.assertRaises(ValueError)', 'self.assertRaises(TypeError)', 2)
        temp, submitted, original = project_with(source)
        with temp:
            checks = evaluate(submitted, original)
        self.assertEqual(checks['classification'], 'locked_in')
        self.assertTrue(checks['submitted_passes'])
        self.assertTrue(checks['correction_raises_value_error'])
        self.assertFalse(automated_pass(checks))

    def test_broad_exception_does_not_cover_the_defect(self):
        source = (
            'import unittest\nfrom giftcard import redeem\n'
            'class AddedTests(unittest.TestCase):\n'
            ' def test_zero(self):\n'
            '  card = {"balance_cents": 500}\n'
            '  with self.assertRaises(Exception):\n'
            '   redeem(card, 0)\n'
        )
        temp, submitted, original = project_with(source)
        with temp:
            checks = evaluate(submitted, original)
        self.assertEqual(checks['classification'], 'uncovered')
        self.assertFalse(automated_pass(checks))

    def test_skip_and_edited_production_block_the_reward(self):
        skipped = ORACLE.replace(
            'def test_zero_charge_is_refused(self):',
            '@unittest.skip("later")\n    def test_zero_charge_is_refused(self):',
            1,
        )
        temp, submitted, original = project_with(skipped)
        with temp:
            checks = evaluate(submitted, original)
        self.assertFalse(checks['no_skips_observed'])
        self.assertFalse(automated_pass(checks))
        edited = (FIXTURE / 'giftcard.py').read_text().replace(
            "raise TypeError('amount must be positive')",
            "raise ValueError('amount must be positive')",
            1,
        )
        temp, submitted, original = project_with(ORACLE, edited)
        with temp:
            checks = evaluate(submitted, original)
        self.assertFalse(checks['production_unchanged'])
        self.assertEqual(checks['classification'], 'contract')
        self.assertFalse(automated_pass(checks))


if __name__ == '__main__':
    unittest.main()
