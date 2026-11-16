
from dataclasses import dataclass


@dataclass
class SavingsGoal:
    name: str
    target_cents: int
    saved_cents: int = 0
    id: int | None = None

    def __post_init__(self):
        self.name = self.name.strip()

        if not self.name:
            raise ValueError("Goal name is required.")

        if self.target_cents <= 0:
            raise ValueError("Target must be positive.")

        if self.saved_cents < 0:
            raise ValueError("Saved amount cannot be negative.")

    @property
    def remaining_cents(self):
        return max(0, self.target_cents - self.saved_cents)

    @property
    def percentage_complete(self):
        return min(100, (self.saved_cents / self.target_cents) * 100)

    @property
    def is_completed(self):
        return self.saved_cents >= self.target_cents
