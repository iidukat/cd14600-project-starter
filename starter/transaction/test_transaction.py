import unittest

from transaction.transaction import Transaction
from transaction.transaction_category import (
    TransactionCategory,
    TransactionExpenseCategory,
)


class TestTransaction(unittest.TestCase):
    def test_transaction_creation(self):
        t = Transaction(
            100, TransactionCategory.EXPENSE, TransactionExpenseCategory.NEEDS
        )
        self.assertEqual(t.amount, 100)
        self.assertEqual(t.category, TransactionCategory.EXPENSE)
        self.assertEqual(t.subcategory, TransactionExpenseCategory.NEEDS)

    def test_transaction_str(self):
        t = Transaction(
            50, TransactionCategory.EXPENSE, TransactionExpenseCategory.WANTS
        )
        self.assertEqual(
            str(t),
            (
                "Transaction("
                "$50, "
                "category='TransactionCategory.EXPENSE', "
                "subcategory='TransactionExpenseCategory.WANTS'"
                ")"
            ),
        )

    def test_transaction_equality(self):
        t1 = Transaction(
            20, TransactionCategory.EXPENSE, TransactionExpenseCategory.WANTS
        )
        t2 = Transaction(
            20, TransactionCategory.EXPENSE, TransactionExpenseCategory.WANTS
        )
        t3 = Transaction(
            30, TransactionCategory.EXPENSE, TransactionExpenseCategory.WANTS
        )
        t4 = Transaction(
            20, TransactionCategory.EXPENSE, TransactionExpenseCategory.GOALS
        )
        self.assertEqual(t1, t2)
        self.assertNotEqual(t1, t3)
        self.assertNotEqual(t1, t4)

    def test_transaction_copy(self):
        original = Transaction(
            20, TransactionCategory.EXPENSE, TransactionExpenseCategory.WANTS
        )
        actual = original.copy()
        self.assertEqual(actual, original)
        self.assertIsNot(actual, original)


if __name__ == "__main__":
    unittest.main()
