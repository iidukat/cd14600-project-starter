# balance.py

import copy

from transaction.transaction_category import (
    TransactionCategory,
    TransactionExpenseCategory,
)


class Balance:
    """Singleton to track the balance."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            instance = super().__new__(cls)
            instance._balance_detail = cls.BalanceDetail()
            instance._observers = []
            cls._instance = instance
        return cls._instance

    @classmethod
    def get_instance(cls):
        return cls()

    def reset(self):
        self._balance_detail = self.BalanceDetail()

    def add_income(self, amount):
        self._balance_detail.add_income(amount)

    def add_expense(self, amount):
        self._balance_detail.add_expense(amount)

    def apply_transaction(self, transaction):
        """
        Apply a Transaction object to update the balance.

        Args:
            transaction (Transaction): The transaction to apply.
        """
        match transaction.category:
            case TransactionCategory.INCOME:
                self._balance_detail.add_income(transaction.amount)
            case TransactionCategory.EXPENSE:
                self._balance_detail.add_expense(
                    transaction.amount, transaction.subcategory
                )
            case _:
                raise ValueError(
                    "Invalid transaction category. "
                    f"category: {transaction.category}"
                )

        self._notify(transaction)

    def get_balance(self):
        """Get the current net balance."""
        return self._balance_detail.total_balance()

    def summary(self):
        """Return a summary string of the net balance."""
        return str(self._balance_detail.summary())

    def register_observer(self, observer):
        self._observers.append(observer)

    def _notify(self, transaction):
        balance_report = self._balance_detail.to_report()
        for observer in self._observers:
            observer.update(balance_report, transaction)

    class BalanceDetail:
        class Expenses:
            def __init__(self):
                self._needs = 0
                self._wants = 0
                self._goals = 0
                self._others = 0

            def add(self, amount, category: TransactionExpenseCategory):
                match category:
                    case TransactionExpenseCategory.NEEDS:
                        self._needs += amount
                    case TransactionExpenseCategory.WANTS:
                        self._wants += amount
                    case TransactionExpenseCategory.GOALS:
                        self._goals += amount
                    case _:
                        self._others += amount

            def total(self):
                return self._needs + self._wants + self._goals + self._others

            def __str__(self):
                return (
                    f"{self.__class__.__name__}("
                    f"_needs={self._needs}, "
                    f"_wants={self._wants}, "
                    f"_goals={self._goals}, "
                    f"_others={self._others}"
                    ")"
                )

            def __eq__(self, other):
                if type(other) is not self.__class__:
                    return NotImplemented

                return (
                    self._needs == other._needs
                    and self._wants == other._wants
                    and self._goals == other._goals
                    and self._others == other._others
                )

        def __init__(self):
            self._income = 0
            self._expenses = self.Expenses()

        def add_income(self, amount):
            self._income += amount

        def add_expense(
            self, amount, category=TransactionExpenseCategory.OTHERS
        ):
            self._expenses.add(amount, category)

        def total_balance(self):
            return self._income - self._expenses.total()

        def summary(self):
            return (
                f"balance: ${self.total_balance()}, "
                f"income: ${self._income}, "
                f"expenses: ${self._expenses.total()}"
            )

        def to_report(self):
            return BalanceReport(
                total_balance=self.total_balance(),
                total_income=self._income,
                total_expenses=self._expenses.total(),
                expenses_for_needs=self._expenses._needs,
                expenses_for_wants=self._expenses._wants,
                expenses_for_goals=self._expenses._goals,
                expenses_for_others=self._expenses._others,
            )

        def __str__(self):
            return (
                f"{self.__class__.__name__}("
                f"_income={self._income}, "
                f"_expenses={self._expenses}"
                ")"
            )

        def __eq__(self, other):
            if type(other) is not self.__class__:
                return NotImplemented

            return (
                self._income == other._income
                and self._expenses == other._expenses
            )


class BalanceReport:
    def __init__(
        self,
        total_balance=0,
        total_income=0,
        total_expenses=0,
        expenses_for_needs=0,
        expenses_for_wants=0,
        expenses_for_goals=0,
        expenses_for_others=0,
    ):
        self.total_balance = total_balance
        self.total_income = total_income
        self.total_expenses = total_expenses
        self.expenses_for_needs = expenses_for_needs
        self.expenses_for_wants = expenses_for_wants
        self.expenses_for_goals = expenses_for_goals
        self.expenses_for_others = expenses_for_others

    def __str__(self):
        return (
            f"{self.__class__.__name__}("
            f"total_balance={self.total_balance}, "
            f"total_income={self.total_income}, "
            f"total_expenses={self.total_expenses}, "
            f"expenses_for_needs={self.expenses_for_needs}, "
            f"expenses_for_wants={self.expenses_for_wants}, "
            f"expenses_for_goals={self.expenses_for_goals}, "
            f"expenses_for_others={self.expenses_for_others}"
            ")"
        )

    def __eq__(self, other):
        if type(other) is not self.__class__:
            return NotImplemented

        return (
            self.total_balance == other.total_balance
            and self.total_income == other.total_income
            and self.total_expenses == other.total_expenses
            and self.expenses_for_needs == other.expenses_for_needs
            and self.expenses_for_wants == other.expenses_for_wants
            and self.expenses_for_goals == other.expenses_for_goals
            and self.expenses_for_others == other.expenses_for_others
        )

    def copy(self):
        return copy.copy(self)
