import unittest
from unittest.mock import Mock, patch

from services.finance_service import FinanceService


class TestFinanceService(unittest.TestCase):
    @patch("services.finance_service.FinanceRepository")
    def test_add_transaction_converts_cents_to_dollars(self, repository_class):
        repository = repository_class.return_value
        service = FinanceService()
        service.add_transaction(" Salary ", "Income", "income", 12345, "2026-11-01")
        repository.add_transaction.assert_called_once_with(
            description="Salary", category="Income",
            transaction_type="income", amount=123.45,
            transaction_date="2026-11-01"
        )

    @patch("services.finance_service.FinanceRepository")
    def test_budget_delegates_to_repository(self, repository_class):
        service = FinanceService()
        service.set_monthly_budget("Food", 200, "2026-11")
        service.repository.set_monthly_budget.assert_called_once_with("Food", 200, "2026-11")

    @patch("services.finance_service.FinanceRepository")
    def test_report_delegates_to_repository(self, repository_class):
        service = FinanceService()
        service.get_monthly_summary("2026-11")
        service.repository.get_monthly_summary.assert_called_once_with("2026-11")


if __name__ == "__main__":
    unittest.main()
