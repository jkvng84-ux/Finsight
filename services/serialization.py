import pickle
import json
import xml.etree.ElementTree as ET
from pathlib import Path


EXPORT_DIR = Path(__file__).resolve().parent.parent / "resources"
EXPORT_DIR.mkdir(exist_ok=True)


def export_json(transactions, filename="transactions.json"):
    path = EXPORT_DIR / filename

    with open(path, "w", encoding="utf-8") as file:
        json.dump(transactions, file, indent=4, ensure_ascii=False)

    return path


def export_xml(transactions, filename="transactions.xml"):
    path = EXPORT_DIR / filename

    root = ET.Element("transactions")

    for transaction in transactions:
        item = ET.SubElement(root, "transaction")

        for key, value in transaction.items():
            field = ET.SubElement(item, key)
            field.text = str(value)

    tree = ET.ElementTree(root)
    tree.write(path, encoding="utf-8", xml_declaration=True)

    return path


def import_json(filename="transactions.json"):
    path = EXPORT_DIR / filename

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def import_xml(filename="transactions.xml"):
    path = EXPORT_DIR / filename

    tree = ET.parse(path)
    root = tree.getroot()

    transactions = []

    for item in root.findall("transaction"):
        transaction = {}

        for field in item:
            transaction[field.tag] = field.text

        transactions.append(transaction)

    return transactions



def export_binary(transactions, filename="transactions.dat"):
    path = EXPORT_DIR / filename

    with open(path, "wb") as file:
        pickle.dump(transactions, file)

    return path


def import_binary(filename="transactions.dat"):
    path = EXPORT_DIR / filename

    with open(path, "rb") as file:
        return pickle.load(file)
