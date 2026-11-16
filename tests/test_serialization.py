
from services import FinanceService
from services.serialization import (
    export_json,
    export_xml,
    import_json,
    import_xml
)

service = FinanceService()
transactions = service.get_transactions()

export_json(transactions)
export_xml(transactions)

json_data = import_json()
xml_data = import_xml()

print("JSON records:", len(json_data))
print("XML records:", len(xml_data))
print("Serialization test successful!")
