"""Basic automated tests for BankEase."""
import tempfile
import unittest
from pathlib import Path
import database
import banking

class BankingTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.old_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_dir.name) / "test_bankease.db"
        database.initialize_database()

    def tearDown(self):
        database.DB_PATH = self.old_path
        self.temp_dir.cleanup()

    def test_deposit(self):
        self.assertEqual(banking.deposit(1001, 500), 25500)

    def test_withdrawal(self):
        self.assertEqual(banking.withdraw(1001, 1000), 24000)

    def test_insufficient_balance(self):
        with self.assertRaises(banking.BankingError):
            banking.withdraw(1001, 30000)

    def test_transfer_updates_both_accounts(self):
        banking.transfer(1001, 1002, 2000)
        self.assertEqual(banking.get_balance(1001), 23000)
        self.assertEqual(banking.get_balance(1002), 32000)

    def test_negative_balance_is_prevented(self):
        with self.assertRaises(banking.BankingError):
            banking.withdraw(1001, 26000)
        self.assertEqual(banking.get_balance(1001), 25000)

if __name__ == "__main__":
    unittest.main()
