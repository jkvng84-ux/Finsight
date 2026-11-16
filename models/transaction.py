
from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Transaction:
    description: str
    category: str
    transaction_type: str
    amount_cents: int
    transaction_date: str
    id: Optional[int] = None

    def __post_init__(self):
        self.description = self.description.strip()
        self.category = self.category.strip()

        if not self.description:
            raise ValueError("Description is required.")

        if not self.category:
            raise ValueError("Category is required.")

        if self.transaction_type not in ("income", "expense"):
            raise ValueError("Invalid transaction type.")

        if self.amount_cents <= 0:
            raise ValueError("Amount must be greater than zero.")

        date.fromisoformat(self.transaction_date)

    def to_dict(self):
        return {
            "id": self.id,
            "description": self.description,
            "category": self.category,
            "transaction_type": self.transaction_type,
            "amount_cents": self.amount_cents,
            "transaction_date": self.transaction_date
        }
