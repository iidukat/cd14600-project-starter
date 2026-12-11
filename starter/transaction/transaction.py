# transaction.py

from transaction.transaction_category import TransactionCategory


class Transaction:
    """Represents a financial transaction with an amount and category."""

    def __init__(self, amount, category: TransactionCategory):
        self.amount = amount
        self.category = category

    def __str__(self):
        return f"{self.__class__.__name__}(${self.amount}, category='{self.category}')"

    def __eq__(self, other):
        if type(other) is not self.__class__:
            return NotImplemented

        return self.amount == other.amount and self.category == other.category
