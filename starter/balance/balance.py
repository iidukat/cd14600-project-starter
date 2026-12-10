# balance.py

from transaction.transaction_category import TransactionCategory


class Balance:
    """Singleton to track the balance."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def get_instance(cls):
        return cls()

    def __init__(self):
        self._balance = 0
        self._observers = []

    def reset(self):
        self._balance = 0

    def add_income(self, amount):
        self._balance += amount

    def add_expense(self, amount):
        self._balance -= amount

    def apply_transaction(self, transaction):
        """
        Apply a Transaction object to update the balance.

        Args:
            transaction (Transaction): The transaction to apply.
        """
        match transaction.category:
            case TransactionCategory.INCOME:
                self._balance += transaction.amount
            case TransactionCategory.EXPENSE:
                self._balance -= transaction.amount
            case _:
                raise ValueError(
                    f"Invalid trancaston category. category: {transaction.category}"
                )

        self._notify(transaction)

    def get_balance(self):
        """Get the current net balance."""
        return self._balance

    def summary(self):
        """Return a summary string of the net balance."""
        return f"net balance: {self._balance}"

    def register_observer(self, observer):
        self._observers.append(observer)

    def _notify(self, transaction):
        for observer in self._observers:
            observer.update(self._balance, transaction)
