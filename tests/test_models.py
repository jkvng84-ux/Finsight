
import unittest
from models import Transaction, Budget, SavingsGoal


class TestFinSightModels(unittest.TestCase):

    def test_valid_transaction(self):
        transaction = Transaction(
            description="Salary",
            category="Income",
            transaction_type="income",
            amount_cents=100000,
            transaction_date="2026-11-16"
        )
        self.assertEqual(transaction.description, "Salary")

    def test_invalid_transaction_type(self):
        with self.assertRaises(ValueError):
            Transaction(
                description="Test",
                category="Food",
                transaction_type="invalid",
                amount_cents=1000,
                transaction_date="2026-11-16"
            )

    def test_budget_remaining(self):
        budget = Budget(
            category="Food",
            month="2026-11",
            limit_cents=10000,
            spent_cents=4000
        )
        self.assertEqual(budget.remaining_cents, 6000)

    def test_savings_goal_percentage(self):
        goal = SavingsGoal(
            name="Laptop",
            target_cents=100000,
            saved_cents=50000
        )
        self.assertEqual(goal.percentage_complete, 50)


if __name__ == "__main__":
    unittest.main()
