from repositories import FinanceRepository
from models import Transaction


class FinanceService:
    """Application service for FinSight financial operations."""

    def __init__(self):
        self.repository = FinanceRepository()

    # Transactions
    def add_transaction(
        self, description, category, transaction_type,
        amount_cents, transaction_date
    ):
        transaction = Transaction(
            description=description,
            category=category,
            transaction_type=transaction_type,
            amount_cents=amount_cents,
            transaction_date=transaction_date,
        )
        return self.repository.add_transaction(
            description=transaction.description,
            category=transaction.category,
            transaction_type=transaction.transaction_type,
            amount=transaction.amount_cents / 100,
            transaction_date=transaction.transaction_date,
        )

    def get_transactions(self):
        return self.repository.get_all_transactions()

    def delete_transaction(self, transaction_id):
        return self.repository.delete_transaction(transaction_id)

    # Dashboard / summaries
    def get_financial_summary(self):
        return self.repository.get_financial_summary()

    # Budgets
    def set_monthly_budget(self, category, amount, month):
        return self.repository.set_monthly_budget(category, amount, month)

    def get_monthly_budgets(self, month):
        return self.repository.get_monthly_budgets(month)

    # Savings goals
    def create_savings_goal(self, name, target_amount):
        return self.repository.create_savings_goal(name, target_amount)

    def get_savings_goals(self):
        return self.repository.get_savings_goals()

    def add_savings(self, goal_id, amount):
        return self.repository.add_savings(goal_id, amount)

    def delete_savings_goal(self, goal_id):
        return self.repository.delete_savings_goal(goal_id)

    # Reports and analytics
    def get_monthly_summary(self, month):
        return self.repository.get_monthly_summary(month)

    def get_expense_breakdown(self, month):
        return self.repository.get_expense_breakdown(month)

    def get_monthly_trends(self, number_of_months=6):
        return self.repository.get_monthly_trends(number_of_months)
