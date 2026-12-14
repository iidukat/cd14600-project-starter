from balance.balance import BalanceReport
from balance.balance_observer import IBalanceObserver
from transaction.transaction import Transaction


class BudgetingStrategy:
    def evaluate(self, balance_report):
        raise NotImplementedError("Subclasses must implement evaluate method.")


class BudgetPlanner(IBalanceObserver):
    def __init__(self, strategy: BudgetingStrategy):
        self._strategy = strategy
        self._last_balance_report = None
        self._last_transaction = None
        self._evaluation_result = None

    def set_strategy(self, strategy: BudgetingStrategy):
        self._strategy = strategy

    def update(self, balance_report, transaction: Transaction):
        self._last_balance_report = balance_report.copy()
        self._last_transaction = transaction.copy()
        self._evaluation_result = self._strategy.evaluate(
            self._last_balance_report
        )

    @property
    def evaluation_result(self):
        return self._evaluation_result


class FiftyThirtyTwentyRuleBudgeting(BudgetingStrategy):
    NEEDS_RATE = 0.5
    WANTS_RATE = 0.3
    GOALS_RATE = 0.2

    def __init__(self, budget):
        self._budget_for_needs = budget * self.NEEDS_RATE
        self._budget_for_wants = budget * self.WANTS_RATE
        self._budget_for_goals = budget * self.GOALS_RATE

    def evaluate(self, balance_report: BalanceReport):
        over_budgets = []

        if self._budget_for_needs < balance_report.expenses_for_needs:
            over_budgets.append(
                (
                    "Needs",
                    self._budget_for_needs,
                    balance_report.expenses_for_needs,
                )
            )

        if self._budget_for_wants < balance_report.expenses_for_wants:
            over_budgets.append(
                (
                    "Wants",
                    self._budget_for_wants,
                    balance_report.expenses_for_wants,
                )
            )

        if self._budget_for_goals < balance_report.expenses_for_goals:
            over_budgets.append(
                (
                    "Goals",
                    self._budget_for_goals,
                    balance_report.expenses_for_goals,
                )
            )

        over_budget_messages = [
            f"{r[0]}(budget=${r[1]}, expenses=${r[2]})" for r in over_budgets
        ]
        if len(over_budget_messages) > 0:
            result = "Over budget. " + ", ".join(over_budget_messages)
        else:
            result = "OK"

        return result


class ZeroBasedBudgeting(BudgetingStrategy):
    def __init__(self, buffer):
        self._buffer = buffer

    def evaluate(self, balance_report: BalanceReport):
        if (
            balance_report.total_income + self._buffer
            < balance_report.total_expenses
        ):
            result = (
                "Over budget. "
                f"income=${balance_report.total_income}, "
                f"buffer=${self._buffer}, "
                f"expenses=${balance_report.total_expenses}"
            )
        else:
            result = "OK"

        return result
