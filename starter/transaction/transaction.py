# transaction.py
import copy

from transaction.transaction_category import (
    TransactionCategory,
    TransactionSubcategory,
)


class Transaction:
    """Represents a financial transaction with an amount and category."""

    def __init__(
        self,
        amount,
        category: TransactionCategory,
        subcategory: TransactionSubcategory = None,
    ):
        self.amount = amount
        self.category = category
        self.subcategory = subcategory

    def __str__(self):
        return (
            f"{self.__class__.__name__}("
            f"${self.amount}, "
            f"category='{self.category}', "
            f"subcategory='{self.subcategory}'"
            ")"
        )

    def __eq__(self, other):
        if type(other) is not self.__class__:
            return NotImplemented

        return (
            self.amount == other.amount
            and self.category == other.category
            and self.subcategory == other.subcategory
        )

    def copy(self):
        return copy.copy(self)
