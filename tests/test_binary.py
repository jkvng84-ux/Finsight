
from services import FinanceService
from services.serialization import export_binary, import_binary

service = FinanceService()
transactions = service.get_transactions()

export_binary(transactions)
restored_data = import_binary()

print("Original records:", len(transactions))
print("Restored records:", len(restored_data))

assert len(transactions) == len(restored_data)
assert transactions == restored_data

print("Binary serialization test successful!")
