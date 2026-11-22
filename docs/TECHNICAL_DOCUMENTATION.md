# FinSight Technical Documentation

## 1. Subject area and requirements

FinSight is a local desktop personal-finance manager. Its core user tasks are recording income and expenses, assigning categories, setting monthly budgets, monitoring savings goals, and reviewing monthly financial summaries. The revised project topic was approved by the lecturer, as confirmed by the student.

### Functional requirements

1. Create, view and delete income/expense transactions.
2. Store monetary values as integer cents in SQLite.
3. Create/update monthly category budgets and compare spending with limits.
4. Create savings goals, add contributions and remove goals.
5. Display dashboard totals, recent transactions, monthly reports and charts.
6. Export transaction records as JSON, XML and binary pickle files.
7. Provide English and Russian navigation/title translations.

### Non-functional requirements

- Local persistence without requiring a remote service.
- Clear separation between UI, application services, repositories and domain models.
- Validation of user-entered data and database constraints.
- Automated tests for models, validators, services, localization and serialization.

## 2. Architecture and design

FinSight uses a layered architecture:

- Presentation: `main.py`, PySide6 widgets and Matplotlib charts.
- Application/service: `services/finance_service.py` coordinates operations and applies model validation.
- Domain: dataclasses in `models/` represent transactions, budgets and savings goals.
- Persistence: `repositories/finance_repository.py` delegates SQL operations to `database.py`.
- Infrastructure utilities: logging, localization, serialization and validation under `services/`.

The Repository pattern separates persistence from application logic. The Service Layer centralizes finance operations. Dataclasses provide concise domain entities. SQLite transactions are managed through a context manager that commits on success and rolls back on exceptions.

### Main data flow

```mermaid
flowchart TD
    A[PySide6 GUI] --> B[FinanceService]
    B --> C[Domain Models]
    B --> D[FinanceRepository]
    D --> E[database.py]
    E --> F[(SQLite finsight.db)]
    A --> G[Localization / Export / Logger]
```

### Transaction creation flow

```mermaid
flowchart TD
    A[User opens Add Transaction] --> B[Enter description, category, type, amount and date]
    B --> C{Input valid?}
    C -- No --> D[Show validation error]
    D --> B
    C -- Yes --> E[Convert amount to integer cents]
    E --> F[FinanceService creates Transaction model]
    F --> G[FinanceRepository]
    G --> H[SQLite insert]
    H --> I[Refresh dashboard and transaction list]
```

## 3. Implementation mapping

| Assignment item | FinSight implementation |
|---|---|
| 3.1 Version control | Git repository and commit history in the student's working copy; configure/push a remote repository if required by the lecturer. |
| 3.2 OOP | Domain dataclasses, encapsulated repository/service responsibilities, Qt widget classes and polymorphic widget behavior inherited from PySide6. |
| 3.3 Documentation tools | Markdown technical documentation, docstrings, README and generated explanatory note. |
| 3.4 Resources | Translation JSON files, database, export resources and log directory. |
| 3.5 User-defined libraries | `models`, `repositories` and `services` Python packages. |
| 3.6 Logging | Python `logging` configured in `services/logger.py`; app startup and export errors are logged. |
| 3.7 Serialization | JSON and XML exports plus binary pickle export in `services/serialization.py`. |
| 3.8 Localization | English/Russian translation dictionaries and language selection for app title/navigation. Full translation of every dialog and report string remains a possible extension. |
| 3.9 Regex | Description, category and YYYY-MM validators in `services/validators.py`. |
| 3.10 Deployment/Docker | PyInstaller Windows build script, Inno Setup installer definition and Docker test image. Build and installer execution must be verified on the student's Windows machine. |
| 4 Unit testing | `python -m unittest discover -s tests -v`; current suite covers models, validators, service delegation, localization, logging and serialization. |

## 4. Data storage

SQLite stores transactions, budgets and savings goals in `finsight.db`. Monetary values are stored as integer cents to avoid floating-point storage errors. SQL parameters are bound rather than interpolated into query strings. The database context manager commits successful operations and rolls back failed operations.

## 5. Validation, logging and serialization

Regex validators constrain descriptions, categories and month identifiers. Domain models enforce non-empty values, valid transaction types, positive monetary values and ISO dates. Application events and failures are written to `logs/finsight.log`.

JSON and XML are interoperable text formats. Binary serialization uses Python pickle for local demonstration. Pickle must only be loaded from trusted files because unpickling untrusted data is unsafe.

## 6. Testing

The automated suite tests core model properties, invalid values, regex rules, localization lookup/fallback, service-to-repository delegation and JSON/XML/binary round trips. The GUI is a desktop application and should additionally be manually smoke-tested on Windows for navigation, transaction CRUD, budgets, savings goals, reports and exports.

## 7. Deployment

`build_windows.ps1` builds the application on Windows using PyInstaller. `installer/FinSight.iss` defines an Inno Setup installer. `Dockerfile` is provided for a repeatable test environment; it is not a replacement for native Windows GUI deployment.

## 8. Known limitations and final verification

- The interface is localized for its title and navigation labels; not every static label/dialog/report string is translated yet.
- The GUI currently offers transaction export, not import. Import helpers exist at service-utility level.
- The student must run the Windows build and installer scripts on the target machine and verify the resulting executable before submission.
- The remote Git repository URL and successful remote push must be recorded by the student if required by the course.
