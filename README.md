# FinSight — Personal Finance Management Desktop Application

FinSight is a Python desktop application for recording income and expenses, managing monthly category budgets, tracking savings goals, and reviewing financial reports. It uses PySide6 for the interface, SQLite for local persistence, and Matplotlib for charts.

## Requirements

- Python 3.11 or newer (the development environment used Python 3.14)
- Windows 10/11 for the supplied Windows build script
- Git

## Run from source (Windows PowerShell)

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again.

## Tests

```powershell
python -m unittest discover -s tests -v
```

## Features

- Income and expense transactions stored locally in `finsight.db`
- Monthly category budgets
- Savings goals and contributions
- Dashboard and monthly reports with charts
- Transaction export to JSON, XML and Python binary-pickle format
- English/Russian language selection for the navigation and application title
- Input validation, logging, model/repository/service separation

## Data and backup

The SQLite database is `finsight.db` beside `main.py`. Close FinSight before copying this file for backup. Keep the database private because it may contain personal financial information.

Binary exports use Python pickle. Import only pickle files created by FinSight or from a trusted source; untrusted pickle files can execute code when loaded. FinSight currently exposes export controls in the Transactions page; import is intentionally not exposed in the GUI.

## Windows executable

Install development dependencies and run:

```powershell
pip install -r requirements-dev.txt
.uild_windows.ps1
```

The script builds a one-folder application with PyInstaller under `dist\FinSight`. The Inno Setup script in `installer\FinSight.iss` can create a Windows installer when Inno Setup 6 is installed. Build on Windows; PyInstaller does not cross-compile Windows executables from Linux.

## Docker

The Dockerfile provides a repeatable Python environment for running the automated test suite. It is not a Windows GUI installer; the desktop GUI should be run natively on Windows for normal use.

```bash
docker build -t finsight-tests .
docker run --rm finsight-tests
```

## Project structure

```text
FinSight/
├── main.py
├── database.py
├── finsight.db
├── models/                 # Domain models
├── repositories/           # SQLite access boundary
├── services/               # Business logic, logging, validation, serialization, localization
├── resources/translations/ # English and Russian translation dictionaries
├── tests/                  # Automated unit tests
├── docs/                   # Technical documentation and test evidence
├── installer/              # Inno Setup installer definition
├── Dockerfile              # Repeatable test environment
└── build_windows.ps1       # Windows executable build
```
