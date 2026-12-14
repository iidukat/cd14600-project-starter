import unittest

from balance.balance import Balance, BalanceReport
from transaction.transaction import Transaction
from transaction.transaction_category import (
    TransactionCategory,
    TransactionExpenseCategory,
)


def _create_balance_detail_expenses_instance(
    needs=0, wants=0, goals=0, others=0
):
    instance = Balance.BalanceDetail.Expenses()
    instance._needs = needs
    instance._wants = wants
    instance._goals = goals
    instance._others = others
    return instance


def _create_balance_detail_instance(
    income=0,
    expenses_for_needs=0,
    expenses_for_wants=0,
    expenses_for_goals=0,
    expenses_for_others=0,
):
    expenses = _create_balance_detail_expenses_instance(
        needs=expenses_for_needs,
        wants=expenses_for_wants,
        goals=expenses_for_goals,
        others=expenses_for_others,
    )
    instance = Balance.BalanceDetail()
    instance._income = income
    instance._expenses = expenses
    return instance


class TestBalance(unittest.TestCase):
    def setUp(self):
        self.balance = Balance.get_instance()
        self.balance.reset()

    def test_initial_balance(self):
        self.assertEqual(self.balance.get_balance(), 0.0)

    def test_singleton_instance(self):
        balance1 = Balance.get_instance()
        balance2 = Balance.get_instance()
        self.assertIs(balance1, balance2)

    def test_add_income(self):
        self.balance.add_income(100)
        expected_balance_detail = _create_balance_detail_instance(income=100)
        self.assertEqual(self.balance._balance_detail, expected_balance_detail)
        self.assertEqual(self.balance.get_balance(), 100)

    def test_shared_balance_preserves_income(self):
        self.balance.add_income(100)
        retrieved = Balance.get_instance()

        self.assertIs(retrieved, self.balance)
        self.assertEqual(retrieved.get_balance(), 100)

    def test_add_expense(self):
        self.balance.add_expense(40)
        expected_balance_detail = _create_balance_detail_instance(
            expenses_for_others=40
        )
        self.assertEqual(self.balance._balance_detail, expected_balance_detail)
        self.assertEqual(self.balance.get_balance(), -40)

    def test_apply_transaction_income(self):
        t = Transaction(150, TransactionCategory.INCOME)
        self.balance.apply_transaction(t)
        self.assertEqual(self.balance.get_balance(), 150)

    def test_apply_transaction_expense(self):
        t = Transaction(60, TransactionCategory.EXPENSE)
        self.balance.apply_transaction(t)
        expected_balance_detail = _create_balance_detail_instance(
            expenses_for_others=60
        )
        self.assertEqual(self.balance._balance_detail, expected_balance_detail)
        self.assertEqual(self.balance.get_balance(), -60)

    def test_apply_transaction_expense_with_subcategory(self):
        t = Transaction(
            60, TransactionCategory.EXPENSE, TransactionExpenseCategory.WANTS
        )
        self.balance.apply_transaction(t)
        expected_balance_detail = _create_balance_detail_instance(
            expenses_for_wants=60
        )
        self.assertEqual(self.balance._balance_detail, expected_balance_detail)
        self.assertEqual(self.balance.get_balance(), -60)

    def test_apply_transaction_invalid_category(self):
        class FakeCategory:
            pass

        t = Transaction(100, FakeCategory())
        with self.assertRaises(ValueError):
            self.balance.apply_transaction(t)

    def test_reset(self):
        self.balance.add_income(100)
        self.balance.add_expense(50)
        self.balance.reset()
        self.assertEqual(self.balance._balance_detail, Balance.BalanceDetail())

    def test_summary(self):
        self.balance.add_income(101)
        self.balance.add_expense(50)
        expected = "balance: $51, income: $101, expenses: $50"
        self.assertEqual(self.balance.summary(), expected)


class TestBalanceDetailExpenses(unittest.TestCase):
    def setUp(self):
        self._expenses = _create_balance_detail_expenses_instance(
            needs=200, wants=150, goals=100, others=50
        )

    def test_balance_detail_expenses_str(self):
        expected = "Expenses(_needs=200, _wants=150, _goals=100, _others=50)"
        self.assertEqual(str(self._expenses), expected)

    def test_balance_detail_expenses_equality_to_the_same_reference(self):
        self.assertEqual(self._expenses, self._expenses)

    def test_balance_detail_expenses_equality_to_equivalent_instance(
        self,
    ):
        other_expenses = _create_balance_detail_expenses_instance(
            needs=200, wants=150, goals=100, others=50
        )
        self.assertEqual(self._expenses, other_expenses)

    def test_balance_detail_expenses_equality_to_non_equivalent_instance(
        self,
    ):
        cases = [
            "_needs",
            "_wants",
            "_goals",
            "_others",
        ]
        for f in cases:
            with self.subTest(msg=f"different in '{f}'", f=f):
                other_expenses = _create_balance_detail_expenses_instance(
                    needs=200, wants=150, goals=100, others=50
                )
                setattr(other_expenses, f, 10_000)
                self.assertNotEqual(self._expenses, other_expenses)

    def test_balance_detail_expenses_equality_to_none(self):
        self.assertNotEqual(self._expenses, None)

    def test_balance_detail_expenses_equality_to_another_class_instance(self):
        class DummyExpenses:
            pass

        self.assertNotEqual(self._expenses, DummyExpenses())

    def test_balance_detail_expenses_add(self):
        cases = [
            (
                TransactionExpenseCategory.NEEDS,
                100,
                _create_balance_detail_expenses_instance(needs=100),
            ),
            (
                TransactionExpenseCategory.WANTS,
                100,
                _create_balance_detail_expenses_instance(wants=100),
            ),
            (
                TransactionExpenseCategory.GOALS,
                100,
                _create_balance_detail_expenses_instance(goals=100),
            ),
            (
                TransactionExpenseCategory.OTHERS,
                100,
                _create_balance_detail_expenses_instance(others=100),
            ),
            (None, 100, _create_balance_detail_expenses_instance(others=100)),
        ]

        for category, amount, expected in cases:
            category_name = category.name if category is not None else None
            with self.subTest(
                msg=f"category={category_name}",
                category=category,
                amount=amount,
                expected=expected,
            ):
                expenses = Balance.BalanceDetail.Expenses()
                expenses.add(amount, category)
                self.assertEqual(expenses, expected)

    def test_balance_detail_expenses_total(self):
        self.assertEqual(self._expenses.total(), 500)


class TestBalanceDetail(unittest.TestCase):
    def setUp(self):
        self._balance_detail = _create_balance_detail_instance(
            income=1_001,
            expenses_for_needs=200,
            expenses_for_wants=150,
            expenses_for_goals=100,
            expenses_for_others=50,
        )

    def test_balance_detail_str(self):
        expected = (
            "BalanceDetail("
            "_income=1001, "
            "_expenses=Expenses("
            "_needs=200, "
            "_wants=150, "
            "_goals=100, "
            "_others=50"
            ")"
            ")"
        )
        self.assertEqual(str(self._balance_detail), expected)

    def test_balance_detail_equality_to_the_same_reference(self):
        self.assertEqual(self._balance_detail, self._balance_detail)

    def test_balance_detail_equality_to_equivalent_instance(self):
        other_balance_detail = _create_balance_detail_instance(
            income=1_001,
            expenses_for_needs=200,
            expenses_for_wants=150,
            expenses_for_goals=100,
            expenses_for_others=50,
        )
        self.assertEqual(self._balance_detail, other_balance_detail)

    def test_balance_detail_equality_to_non_equivalent_instance(self):
        cases = [
            ("_income", 11_001),
            (
                "_expenses",
                _create_balance_detail_expenses_instance(
                    needs=1200, wants=150, goals=100, others=50
                ),
            ),
        ]
        for f, d in cases:
            with self.subTest(msg=f"different in '{f}'", f=f, d=d):
                other_balance_detail = _create_balance_detail_instance(
                    income=1_001,
                    expenses_for_needs=200,
                    expenses_for_wants=150,
                    expenses_for_goals=100,
                    expenses_for_others=50,
                )
                setattr(other_balance_detail, f, d)
                self.assertNotEqual(self._balance_detail, other_balance_detail)

    def test_balance_detail_equality_to_none(self):
        self.assertNotEqual(self._balance_detail, None)

    def test_balance_detail_equality_to_another_class_instance(self):
        class DummyBalanceDetail:
            pass

        self.assertNotEqual(self._balance_detail, DummyBalanceDetail())

    def test_balance_detail_add_income(self):
        self._balance_detail.add_income(100)
        expected = _create_balance_detail_instance(
            income=1_101,
            expenses_for_needs=200,
            expenses_for_wants=150,
            expenses_for_goals=100,
            expenses_for_others=50,
        )
        self.assertEqual(self._balance_detail, expected)

    def test_balance_detail_add_expense(self):
        self._balance_detail.add_expense(100, TransactionExpenseCategory.WANTS)
        expected = _create_balance_detail_instance(
            income=1_001,
            expenses_for_needs=200,
            expenses_for_wants=250,
            expenses_for_goals=100,
            expenses_for_others=50,
        )
        self.assertEqual(self._balance_detail, expected)

    def test_balance_detail_total_balance(self):
        self.assertEqual(self._balance_detail.total_balance(), 501)

    def test_balance_detail_summary(self):
        expected = "balance: $501, income: $1001, expenses: $500"
        self.assertEqual(self._balance_detail.summary(), expected)

    def test_balance_detail_to_report(self):
        expected = BalanceReport(
            total_balance=501,
            total_income=1_001,
            total_expenses=500,
            expenses_for_needs=200,
            expenses_for_wants=150,
            expenses_for_goals=100,
            expenses_for_others=50,
        )
        self.assertEqual(self._balance_detail.to_report(), expected)


class TestBalanceReport(unittest.TestCase):
    def setUp(self):
        self._balance_report = BalanceReport(
            total_balance=501,
            total_income=1_001,
            total_expenses=500,
            expenses_for_needs=200,
            expenses_for_wants=150,
            expenses_for_goals=100,
            expenses_for_others=50,
        )

    def test_balance_report_creation(self):
        self.assertEqual(self._balance_report.total_balance, 501)
        self.assertEqual(self._balance_report.total_income, 1_001)
        self.assertEqual(self._balance_report.total_expenses, 500)
        self.assertEqual(self._balance_report.expenses_for_needs, 200)
        self.assertEqual(self._balance_report.expenses_for_wants, 150)
        self.assertEqual(self._balance_report.expenses_for_goals, 100)
        self.assertEqual(self._balance_report.expenses_for_others, 50)

    def test_balance_report_str(self):
        expected = (
            "BalanceReport("
            "total_balance=501, "
            "total_income=1001, "
            "total_expenses=500, "
            "expenses_for_needs=200, "
            "expenses_for_wants=150, "
            "expenses_for_goals=100, "
            "expenses_for_others=50"
            ")"
        )
        self.assertEqual(str(self._balance_report), expected)

    def test_balance_report_equality_to_the_same_reference(self):
        self.assertEqual(self._balance_report, self._balance_report)

    def test_balance_report_equality_to_equivalent_instance(self):
        other_balance_report = BalanceReport(
            total_balance=501,
            total_income=1_001,
            total_expenses=500,
            expenses_for_needs=200,
            expenses_for_wants=150,
            expenses_for_goals=100,
            expenses_for_others=50,
        )
        self.assertEqual(self._balance_report, other_balance_report)

    def test_balance_report_equality_to_non_equivalent_instance(self):

        cases = [
            "total_balance",
            "total_income",
            "total_expenses",
            "expenses_for_needs",
            "expenses_for_wants",
            "expenses_for_goals",
            "expenses_for_others",
        ]

        for f in cases:
            with self.subTest(msg=f"different in '{f}'", f=f):
                other_balance_report = BalanceReport(
                    total_balance=501,
                    total_income=1_001,
                    total_expenses=500,
                    expenses_for_needs=200,
                    expenses_for_wants=150,
                    expenses_for_goals=100,
                    expenses_for_others=50,
                )
                setattr(other_balance_report, f, 10_000)
                self.assertNotEqual(self._balance_report, other_balance_report)

    def test_balance_report_equality_to_none(self):
        self.assertNotEqual(self._balance_report, None)

    def test_balance_report_equality_to_another_class_instance(self):
        class DummyBalanceReport:
            pass

        self.assertNotEqual(self._balance_report, DummyBalanceReport())

    def test_balance_report_copy(self):
        actual = self._balance_report.copy()
        self.assertEqual(actual, self._balance_report)
        self.assertIsNot(actual, self._balance_report)


if __name__ == "__main__":
    unittest.main()
