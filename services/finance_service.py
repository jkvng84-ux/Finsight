
from repositories import FinanceRepository
from models import Transaction


class FinanceService:
    """Handles FinSight business logic."""

    def __init__(self):
        self.repository = FinanceRepository()

    def add_transaction(
        self,
        description,
        category,
        transaction_type,
        amount_cents,
        transaction_date
    ):
        transaction = Transaction(
            description=description,
            category=category,
            transaction_type=transaction_type,
            amount_cents=amount_cents,
            transaction_date=transaction_date
        )

        return self.repository.add_transaction(
            description=transaction.description,
            category=transaction.category,
            transaction_type=transaction.transaction_type,
            amount=transaction.amount_cents / 100,
            transaction_date=transaction.transaction_date
        )

    def get_transactions(self):
        return self.repository.get_all_transactions()

    def delete_transaction(self, transaction_id):
        return self.repository.delete_transaction(transaction_id)

    def get_financial_summary(self):
        return self.repository.get_financial_summary()

    def get_savings_goals(self):
        return self.repository.get_savings_goals()
