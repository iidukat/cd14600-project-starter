from enum import Enum


class TransactionCategory(Enum):
    INCOME = "Income"
    EXPENSE = "Expense"


class TransactionSubcategory(Enum):
    pass


class TransactionExpenseCategory(TransactionSubcategory):
    NEEDS = "Needs"
    WANTS = "Wants"
    GOALS = "Goals"
    OTHERS = "Others"
