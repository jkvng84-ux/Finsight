
from dataclasses import dataclass


@dataclass
class Budget:
    category: str
    month: str
    limit_cents: int
    spent_cents: int = 0
    id: int | None = None

    def __post_init__(self):
        self.category = self.category.strip()

        if not self.category:
            raise ValueError("Category is required.")

        if self.limit_cents <= 0:
            raise ValueError("Budget limit must be positive.")

        if self.spent_cents < 0:
            raise ValueError("Spent amount cannot be negative.")

    @property
    def remaining_cents(self):
        return self.limit_cents - self.spent_cents

    @property
    def percentage_used(self):
        return (self.spent_cents / self.limit_cents) * 100
