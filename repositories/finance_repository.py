
import database


class FinanceRepository:
    """Handles database operations for FinSight."""

    def initialize(self):
        database.initialize_database()

    # Transactions

    def add_transaction(self, **transaction_data):
        return database.add_transaction(**transaction_data)

    def get_all_transactions(self):
        return database.get_all_transactions()

    def delete_transaction(self, transaction_id):
        return database.delete_transaction(transaction_id)

    # Financial summaries

    def get_financial_summary(self):
        return database.get_financial_summary()

    def get_monthly_summary(self, month):
        return database.get_monthly_summary(month)

    def get_monthly_trends(self, number_of_months=6):
        return database.get_monthly_trends(number_of_months)

    def get_expense_breakdown(self, month):
        return database.get_expense_breakdown(month)

    # Budgets

    def set_monthly_budget(self, category, amount, month):
        return database.set_monthly_budget(category, amount, month)

    def get_monthly_budgets(self, month):
        return database.get_monthly_budgets(month)

    # Savings goals

    def create_savings_goal(self, name, target_amount):
        return database.create_savings_goal(name, target_amount)

    def get_savings_goals(self):
        return database.get_savings_goals()

    def add_savings(self, goal_id, amount):
        return database.add_savings(goal_id, amount)

    def delete_savings_goal(self, goal_id):
        return database.delete_savings_goal(goal_id)
