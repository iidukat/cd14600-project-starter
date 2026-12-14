import unittest

from balance.balance import Balance, BalanceReport
from budget.budget_planner import (
    BudgetingStrategy,
    BudgetPlanner,
    FiftyThirtyTwentyRuleBudgeting,
    ZeroBasedBudgeting,
)
from transaction.transaction import Transaction
from transaction.transaction_category import (
    TransactionCategory,
    TransactionExpenseCategory,
)


class TestBudgetPlanner(unittest.TestCase):
    class MockBudgetingStrategy(BudgetingStrategy):
        MOCK_EVALUATION_RESULT = "MockBudgetingStrategy said OK"

        def evaluate(self, balance_report):
            self._passed_balance_report = balance_report
            return self.__class__.MOCK_EVALUATION_RESULT

    def test_budget_planner_has_budget_strategy_evaluate(self):
        budget_strategy = self.MockBudgetingStrategy()
        budget_planner = BudgetPlanner(budget_strategy)

        transaction = Transaction(
            amount=50,
            category=TransactionCategory.EXPENSE,
            subcategory=TransactionExpenseCategory.WANTS,
        )
        balance_report = BalanceReport(
            total_balance=500,
            total_income=1_000,
            total_expenses=500,
            expenses_for_needs=200,
            expenses_for_wants=150,
            expenses_for_goals=100,
            expenses_for_others=50,
        )
        budget_planner.update(balance_report, transaction)

        self.assertEqual(budget_planner._last_balance_report, balance_report)
        self.assertIsNot(budget_planner._last_balance_report, balance_report)
        self.assertEqual(budget_planner._last_transaction, transaction)
        self.assertIsNot(budget_planner._last_transaction, transaction)
        self.assertIs(
            budget_strategy._passed_balance_report,
            budget_planner._last_balance_report,
        )
        self.assertEqual(
            budget_planner._evaluation_result,
            self.MockBudgetingStrategy.MOCK_EVALUATION_RESULT,
        )

    def test_balance_update_triggers_budget_planner_update(self):
        balance = Balance.get_instance()
        balance.reset()

        budget_strategy = self.MockBudgetingStrategy()
        budget_planner = BudgetPlanner(budget_strategy)
        balance.register_observer(budget_planner)

        transaction = Transaction(
            amount=50,
            category=TransactionCategory.EXPENSE,
            subcategory=TransactionExpenseCategory.WANTS,
        )
        balance.apply_transaction(transaction)

        expected_balance_report = BalanceReport(
            total_balance=-50,
            total_income=0,
            total_expenses=50,
            expenses_for_needs=0,
            expenses_for_wants=50,
            expenses_for_goals=0,
            expenses_for_others=0,
        )

        self.assertEqual(
            budget_planner._last_balance_report, expected_balance_report
        )
        self.assertEqual(budget_planner._last_transaction, transaction)
        self.assertEqual(
            budget_planner._evaluation_result,
            self.MockBudgetingStrategy.MOCK_EVALUATION_RESULT,
        )


class TestFiftyThirtyTwentyRuleBudgeting(unittest.TestCase):
    def setUp(self):
        budget = 1_000
        self._budgeting_strategy = FiftyThirtyTwentyRuleBudgeting(budget)

    def test_budget_strategy_says_ok_when_any_category_does_not_exceed_budget(
        self,
    ):
        balance_report = BalanceReport(
            total_balance=450,
            total_income=1_500,
            total_expenses=1_050,
            expenses_for_needs=500,
            expenses_for_wants=300,
            expenses_for_goals=200,
            expenses_for_others=50,
        )
        actual = self._budgeting_strategy.evaluate(balance_report)
        self.assertEqual(actual, "OK")

    def test_budget_strategy_warns_when_all_category_exceeds_budget(self):
        balance_report = BalanceReport(
            total_balance=447,
            total_income=1_500,
            total_expenses=1_053,
            expenses_for_needs=501,
            expenses_for_wants=301,
            expenses_for_goals=201,
            expenses_for_others=50,
        )
        actual = self._budgeting_strategy.evaluate(balance_report)
        expected = (
            "Over budget. "
            "Needs(budget=$500.0, expenses=$501), "
            "Wants(budget=$300.0, expenses=$301), "
            "Goals(budget=$200.0, expenses=$201)"
        )
        self.assertEqual(actual, expected)

    def test_budget_strategy_warns_when_a_category_exceeds_budget(self):
        cases = [
            (
                "Needs exceeds budget",
                BalanceReport(total_balance=-501, expenses_for_needs=501),
                "Over budget. Needs(budget=$500.0, expenses=$501)",
            ),
            (
                "Wants exceeds budget",
                BalanceReport(total_balance=-301, expenses_for_wants=301),
                "Over budget. Wants(budget=$300.0, expenses=$301)",
            ),
            (
                "Goals exceeds budget",
                BalanceReport(total_balance=-201, expenses_for_goals=201),
                "Over budget. Goals(budget=$200.0, expenses=$201)",
            ),
        ]
        for label, balance_report, expected in cases:
            with self.subTest(
                msg=label, balance_report=balance_report, expected=expected
            ):
                actual = self._budgeting_strategy.evaluate(balance_report)
                self.assertEqual(actual, expected)


class TestZeroBasedBudgeting(unittest.TestCase):
    def setUp(self):
        buffer = 100
        self._budgeting_strategy = ZeroBasedBudgeting(buffer)

    def test_budgeting_strategy_says_ok_when_expenses_does_not_exceed_income(
        self,
    ):
        balance_report = BalanceReport(
            total_income=500, total_expenses=500, expenses_for_needs=500
        )
        actual = self._budgeting_strategy.evaluate(balance_report)
        self.assertEqual(actual, "OK")

    def test_budgeting_strategy_says_ok_when_expenses_falls_in_income_buffer(
        self,
    ):
        balance_report = BalanceReport(
            total_income=500, total_expenses=600, expenses_for_needs=600
        )
        actual = self._budgeting_strategy.evaluate(balance_report)
        self.assertEqual(actual, "OK")

    def test_budgeting_strategy_warns_when_expenses_exceeds_income_over_buffer(
        self,
    ):
        balance_report = BalanceReport(
            total_income=500, total_expenses=601, expenses_for_needs=601
        )
        actual = self._budgeting_strategy.evaluate(balance_report)
        expected = "Over budget. income=$500, buffer=$100, expenses=$601"
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
