import sys
from datetime import date

from PySide6.QtCore import Qt, QDate
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton, QFileDialog,
    QVBoxLayout, QHBoxLayout, QGridLayout, QFrame, QStackedWidget,
    QScrollArea, QDialog, QLineEdit, QComboBox, QDoubleSpinBox,
    QDateEdit, QFormLayout, QMessageBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QProgressBar, QInputDialog
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

from database import initialize_database

from services import FinanceService
from services.logger import logger
from services.serialization import export_json, export_xml, export_binary
from services.localization import Localization


# ---------------------------------------------------------
# FINSIGHT PREMIUM DESIGN SYSTEM
# ---------------------------------------------------------

NAVY = "#0B1220"
SIDEBAR = "#101A2C"
CARD = "#172438"
CARD_LIGHT = "#1D2D43"
ACCENT = "#2DD4BF"
GREEN = "#34D399"
RED = "#FB7185"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
BORDER = "#29384D"

CATEGORIES = [
    "Food", "Transport", "Housing", "Utilities",
    "Entertainment", "Shopping", "Health",
    "Education", "Salary", "Other"
]


def money(cents):
    return f"${cents / 100:,.2f}"


def make_label(text, style="normal"):
    label = QLabel(text)
    object_names = {
        "title": "pageTitle",
        "subtitle": "subtitle",
        "muted": "muted",
        "eyebrow": "eyebrow",
        "section": "sectionTitle",
    }
    if style in object_names:
        label.setObjectName(object_names[style])
    return label


def make_button(text, primary=False, danger=False):
    button = QPushButton(text)
    if primary:
        button.setObjectName("primaryButton")
    elif danger:
        button.setObjectName("dangerButton")
    else:
        button.setObjectName("secondaryButton")
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    return button


def make_card():
    card = QFrame()
    card.setObjectName("metricCard")
    return card


def make_scroll_page():
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    scroll.setObjectName("pageScroll")

    page = QWidget()
    page.setObjectName("pageContent")
    layout = QVBoxLayout(page)
    layout.setContentsMargins(30, 26, 30, 30)
    layout.setSpacing(20)

    scroll.setWidget(page)
    return scroll, page, layout


# ---------------------------------------------------------
# TRANSACTION DIALOG
# ---------------------------------------------------------

class TransactionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Transaction")
        self.setMinimumWidth(410)

        layout = QFormLayout(self)

        self.description = QLineEdit()
        self.description.setPlaceholderText("e.g. Monthly salary")

        self.category = QComboBox()
        self.category.addItems(CATEGORIES)

        self.transaction_type = QComboBox()
        self.transaction_type.addItems(["Expense", "Income"])

        self.amount = QDoubleSpinBox()
        self.amount.setRange(0.01, 100000000)
        self.amount.setPrefix("$ ")
        self.amount.setDecimals(2)

        self.transaction_date = QDateEdit()
        self.transaction_date.setDate(QDate.currentDate())
        self.transaction_date.setCalendarPopup(True)
        self.transaction_date.setDisplayFormat("dd MMM yyyy")

        layout.addRow("Description", self.description)
        layout.addRow("Category", self.category)
        layout.addRow("Transaction type", self.transaction_type)
        layout.addRow("Amount", self.amount)
        layout.addRow("Date", self.transaction_date)

        save = make_button("Save Transaction", primary=True)
        save.clicked.connect(self.validate_and_accept)
        layout.addRow(save)

    def validate_and_accept(self):
        if not self.description.text().strip():
            QMessageBox.warning(
                self, "Missing description",
                "Please enter a transaction description."
            )
            return
        self.accept()

    def get_data(self):
        return {
            "description": self.description.text(),
            "category": self.category.currentText(),
            "transaction_type": self.transaction_type.currentText().lower(),
            "amount": self.amount.value(),
            "transaction_date": self.transaction_date.date().toString("yyyy-MM-dd")
        }


# ---------------------------------------------------------
# FINANCIAL CHARTS
# ---------------------------------------------------------

class FinancialChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.figure = Figure(figsize=(8, 3.2))
        self.figure.set_facecolor(CARD)
        self.canvas = FigureCanvasQTAgg(self.figure)
        layout.addWidget(self.canvas)

    def draw_cash_flow(self, trends):
        self.figure.clear()
        self.figure.set_facecolor(CARD)
        axis = self.figure.add_subplot(111)
        axis.set_facecolor(CARD)

        if trends:
            positions = list(range(len(trends)))
            width = 0.34
            incomes = [item["income"] / 100 for item in trends]
            expenses = [item["expenses"] / 100 for item in trends]
            months = [item["month"] for item in trends]

            axis.bar(
                [p - width / 2 for p in positions],
                incomes, width, label="Income", color=GREEN
            )
            axis.bar(
                [p + width / 2 for p in positions],
                expenses, width, label="Expenses", color=RED
            )
            axis.set_xticks(positions)
            axis.set_xticklabels(months, color=MUTED)
            axis.legend(
                facecolor=CARD_LIGHT, labelcolor=TEXT, frameon=False
            )
        else:
            axis.text(
                0.5, 0.5, "No financial data available yet",
                color=MUTED, ha="center", va="center",
                transform=axis.transAxes
            )

        axis.set_title(
            "Monthly Cash Flow", color=TEXT,
            fontsize=12, fontweight="bold", loc="left"
        )
        axis.tick_params(axis="y", colors=MUTED)
        axis.grid(axis="y", color=BORDER, alpha=0.5)
        axis.set_axisbelow(True)
        for spine in axis.spines.values():
            spine.set_visible(False)

        self.figure.tight_layout()
        self.canvas.draw()

    def draw_expenses(self, breakdown):
        self.figure.clear()
        self.figure.set_facecolor(CARD)
        axis = self.figure.add_subplot(111)
        axis.set_facecolor(CARD)

        if breakdown:
            labels = [item["category"] for item in breakdown]
            values = [item["total_cents"] / 100 for item in breakdown]
            axis.pie(
                values,
                labels=labels,
                autopct="%1.1f%%",
                startangle=90,
                textprops={"color": TEXT, "fontsize": 9},
                wedgeprops={"width": 0.42, "edgecolor": CARD}
            )
        else:
            axis.text(
                0.5, 0.5, "No expenses recorded",
                color=MUTED, ha="center", va="center",
                transform=axis.transAxes
            )

        axis.set_title(
            "Expense Breakdown", color=TEXT,
            fontsize=12, fontweight="bold"
        )
        self.figure.tight_layout()
        self.canvas.draw()


# ---------------------------------------------------------
# MAIN APPLICATION
# ---------------------------------------------------------

class FinSightApp(QMainWindow):
    def __init__(self):
        super().__init__()
        initialize_database()
        self.finance_service = FinanceService()
        self.localization = Localization("en")
        self.current_language = "en"
        logger.info("FinSight application initialized")

        self.current_page = 0
        self.nav_buttons = []

        self.setWindowTitle("FinSight | Premium Personal Finance")
        self.setMinimumSize(1100, 720)
        self.resize(1380, 880)

        self.build_interface()
        self.apply_theme()
        self.refresh_all()

    # -----------------------------------------------------
    # MAIN WINDOW AND NAVIGATION
    # -----------------------------------------------------

    def build_interface(self):
        central = QWidget()
        central.setObjectName("mainBackground")
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.build_sidebar(main_layout)

        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack, 1)

        self.dashboard_page = self.build_dashboard_page()
        self.transactions_page = self.build_transactions_page()
        self.budgets_page = self.build_budgets_page()
        self.savings_page = self.build_savings_page()
        self.reports_page = self.build_reports_page()

        for page in (
            self.dashboard_page,
            self.transactions_page,
            self.budgets_page,
            self.savings_page,
            self.reports_page
        ):
            self.stack.addWidget(page)

        self.navigate(0)

    def build_sidebar(self, main_layout):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(225)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(20, 28, 20, 22)
        layout.setSpacing(12)

        logo = QLabel("FinSight")
        logo.setObjectName("logo")
        layout.addWidget(logo)

        caption = make_label("PERSONAL FINANCE", "eyebrow")
        layout.addWidget(caption)
        layout.addSpacing(35)

        workspace = QLabel("WORKSPACE")
        workspace.setObjectName("sidebarCaption")
        layout.addWidget(workspace)

        navigation = [
            ("▦   Dashboard", 0),
            ("⇄   Transactions", 1),
            ("▤   Budgets", 2),
            ("◎   Savings Goals", 3),
            ("◷   Reports", 4)
        ]

        for label, page_index in navigation:
            button = QPushButton(label)
            button.setObjectName("navButton")
            button.setMinimumHeight(46)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(
                lambda checked=False, i=page_index: self.navigate(i)
            )
            layout.addWidget(button)
            self.nav_buttons.append(button)

        layout.addStretch()

        appearance = make_button("⚙   Appearance")
        appearance.clicked.connect(self.show_appearance)
        layout.addWidget(appearance)

        footer = QLabel("FINANCIAL CLARITY.\nBETTER DECISIONS.")
        footer.setObjectName("sidebarFooter")
        layout.addWidget(footer)

        main_layout.addWidget(sidebar)

    def navigate(self, index):
        self.current_page = index
        self.stack.setCurrentIndex(index)

        for i, button in enumerate(self.nav_buttons):
            button.setProperty("active", i == index)
            button.style().unpolish(button)
            button.style().polish(button)

        self.refresh_current_page()

    def refresh_current_page(self):
        refreshers = {
            0: self.refresh_dashboard,
            1: self.refresh_transactions,
            2: self.refresh_budgets,
            3: self.refresh_savings,
            4: self.refresh_reports
        }
        refreshers[self.current_page]()

    # -----------------------------------------------------
    # DASHBOARD
    # -----------------------------------------------------

    def build_dashboard_page(self):
        scroll, page, layout = make_scroll_page()

        header = QHBoxLayout()
        title_area = QVBoxLayout()
        title_area.addWidget(make_label("OVERVIEW", "eyebrow"))
        title_area.addWidget(make_label("Financial Dashboard", "title"))
        title_area.addWidget(
            make_label("Your money, clearly in view.", "subtitle")
        )
        header.addLayout(title_area)
        header.addStretch()

        add_button = make_button("+  Add Transaction", primary=True)
        add_button.clicked.connect(self.open_transaction_dialog)
        header.addWidget(add_button)
        layout.addLayout(header)

        balance_card = QFrame()
        balance_card.setObjectName("balanceCard")
        balance_layout = QVBoxLayout(balance_card)
        balance_layout.setContentsMargins(26, 22, 26, 22)
        balance_layout.addWidget(make_label("TOTAL NET BALANCE", "eyebrow"))

        self.dashboard_balance = QLabel("$0.00")
        self.dashboard_balance.setObjectName("balanceAmount")
        balance_layout.addWidget(self.dashboard_balance)
        balance_layout.addWidget(
            make_label(
                "Income minus expenses across all recorded transactions",
                "subtitle"
            )
        )
        layout.addWidget(balance_card)

        metrics = QGridLayout()
        metrics.setSpacing(15)
        self.dashboard_income = QLabel("$0.00")
        self.dashboard_expenses = QLabel("$0.00")

        metrics.addWidget(
            self.metric_widget("TOTAL INCOME", self.dashboard_income, GREEN),
            0, 0
        )
        metrics.addWidget(
            self.metric_widget("TOTAL EXPENSES", self.dashboard_expenses, RED),
            0, 1
        )
        layout.addLayout(metrics)

        chart_card = make_card()
        chart_layout = QVBoxLayout(chart_card)
        chart_layout.setContentsMargins(18, 16, 18, 16)
        chart_layout.addWidget(make_label("Cash Flow Overview", "section"))

        self.dashboard_chart = FinancialChart()
        self.dashboard_chart.setMinimumHeight(300)
        chart_layout.addWidget(self.dashboard_chart)
        layout.addWidget(chart_card)

        recent_heading = QHBoxLayout()
        recent_heading.addWidget(make_label("Recent Transactions", "section"))
        recent_heading.addStretch()
        view_all = make_button("View all transactions")
        view_all.clicked.connect(lambda: self.navigate(1))
        recent_heading.addWidget(view_all)
        layout.addLayout(recent_heading)

        self.recent_table = self.create_transaction_table()
        self.recent_table.setMaximumHeight(270)
        layout.addWidget(self.recent_table)

        return scroll

    def metric_widget(self, heading, value_label, color):
        card = make_card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 18, 20, 18)

        caption = QLabel(heading)
        caption.setObjectName("metricCaption")
        value_label.setStyleSheet(
            f"color: {color}; font-size: 21pt; font-weight: 750;"
        )
        layout.addWidget(caption)
        layout.addWidget(value_label)
        return card

    # -----------------------------------------------------
    # TRANSACTIONS
    # -----------------------------------------------------

    def build_transactions_page(self):
        scroll, page, layout = make_scroll_page()

        layout.addWidget(make_label("ACTIVITY", "eyebrow"))
        layout.addWidget(make_label("Transactions", "title"))
        layout.addWidget(
            make_label(
                "Search and manage your financial activity.", "subtitle"
            )
        )

        filters = QHBoxLayout()

        self.transaction_search = QLineEdit()
        self.transaction_search.setPlaceholderText("Search transactions...")
        self.transaction_search.textChanged.connect(
            self.refresh_transactions
        )

        self.transaction_category_filter = QComboBox()
        self.transaction_category_filter.addItem("All categories")
        self.transaction_category_filter.addItems(CATEGORIES)
        self.transaction_category_filter.currentTextChanged.connect(
            self.refresh_transactions
        )

        self.transaction_type_filter = QComboBox()
        self.transaction_type_filter.addItems([
            "All types", "Income", "Expense"
        ])
        self.transaction_type_filter.currentTextChanged.connect(
            self.refresh_transactions
        )

        filters.addWidget(self.transaction_search, 2)
        filters.addWidget(self.transaction_category_filter, 1)
        filters.addWidget(self.transaction_type_filter, 1)
        layout.addLayout(filters)

        actions = QHBoxLayout()
        actions.addWidget(make_label("All Transactions", "section"))
        actions.addStretch()

        add_button = make_button("+ Add Transaction", primary=True)
        add_button.clicked.connect(self.open_transaction_dialog)
        actions.addWidget(add_button)

        delete_button = make_button("Delete Selected", danger=True)
        delete_button.clicked.connect(self.delete_selected_transaction)
        actions.addWidget(delete_button)

        export_json_button = make_button("Export JSON")
        export_json_button.clicked.connect(lambda: self.export_transactions("json"))
        actions.addWidget(export_json_button)

        export_xml_button = make_button("Export XML")
        export_xml_button.clicked.connect(lambda: self.export_transactions("xml"))
        actions.addWidget(export_xml_button)

        export_binary_button = make_button("Export Binary")
        export_binary_button.clicked.connect(lambda: self.export_transactions("binary"))
        actions.addWidget(export_binary_button)
        layout.addLayout(actions)

        self.transactions_table = self.create_transaction_table()
        layout.addWidget(self.transactions_table)

        return scroll

    def create_transaction_table(self):
        table = QTableWidget(0, 6)
        table.setHorizontalHeaderLabels([
            "ID", "Description", "Category",
            "Type", "Amount", "Date"
        ])
        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        table.verticalHeader().setVisible(False)
        table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        table.setAlternatingRowColors(True)
        return table

    def populate_transaction_table(self, table, transactions):
        table.setRowCount(len(transactions))

        for row, transaction in enumerate(transactions):
            values = [
                transaction["id"],
                transaction["description"],
                transaction["category"],
                transaction["transaction_type"].title(),
                money(transaction["amount_cents"]),
                transaction["transaction_date"]
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column == 4:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight |
                        Qt.AlignmentFlag.AlignVCenter
                    )
                table.setItem(row, column, item)

    def refresh_transactions(self):
        if not hasattr(self, "transactions_table"):
            return

        transactions = self.finance_service.get_transactions()
        search = self.transaction_search.text().strip().lower()
        category = self.transaction_category_filter.currentText()
        transaction_type = self.transaction_type_filter.currentText().lower()

        filtered = []
        for transaction in transactions:
            searchable = (
                transaction["description"] + " " + transaction["category"]
            ).lower()

            if search and search not in searchable:
                continue
            if category != "All categories" and transaction["category"] != category:
                continue
            if transaction_type != "all types" and (
                transaction["transaction_type"] != transaction_type
            ):
                continue

            filtered.append(transaction)

        self.populate_transaction_table(self.transactions_table, filtered)

    # -----------------------------------------------------
    # BUDGETS
    # -----------------------------------------------------

    def build_budgets_page(self):
        scroll, page, layout = make_scroll_page()

        layout.addWidget(make_label("SPENDING CONTROL", "eyebrow"))
        layout.addWidget(make_label("Monthly Budgets", "title"))
        layout.addWidget(
            make_label(
                "Plan your spending and stay within your limits.", "subtitle"
            )
        )

        header = QHBoxLayout()
        self.budget_month_label = make_label("", "subtitle")
        header.addWidget(self.budget_month_label)
        header.addStretch()

        add_button = make_button("+ Set Budget", primary=True)
        add_button.clicked.connect(self.create_budget)
        header.addWidget(add_button)
        layout.addLayout(header)

        self.budget_summary = QLabel()
        self.budget_summary.setObjectName("summaryCard")
        layout.addWidget(self.budget_summary)

        self.budget_grid = QGridLayout()
        self.budget_grid.setSpacing(16)
        layout.addLayout(self.budget_grid)

        return scroll

    def create_budget(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Set Monthly Budget")
        form = QFormLayout(dialog)

        category = QComboBox()
        category.addItems(CATEGORIES)

        amount = QDoubleSpinBox()
        amount.setRange(0.01, 100000000)
        amount.setPrefix("$ ")
        amount.setDecimals(2)

        form.addRow("Category", category)
        form.addRow("Monthly limit", amount)

        save = make_button("Save Budget", primary=True)
        save.clicked.connect(dialog.accept)
        form.addRow(save)

        if dialog.exec():
            try:
                self.finance_service.set_monthly_budget(
                    category.currentText(),
                    amount.value(),
                    date.today().strftime("%Y-%m")
                )
                self.refresh_budgets()
            except Exception as error:
                QMessageBox.critical(self, "Budget error", str(error))

    def refresh_budgets(self):
        if not hasattr(self, "budget_grid"):
            return

        self.clear_layout(self.budget_grid)

        month = date.today().strftime("%Y-%m")
        budgets = self.finance_service.get_monthly_budgets(month)
        self.budget_month_label.setText(date.today().strftime("%B %Y"))

        total_limit = sum(b["limit_cents"] for b in budgets)
        total_spent = sum(b["spent_cents"] for b in budgets)

        self.budget_summary.setText(
            f"TOTAL BUDGET   {money(total_limit)}      "
            f"TOTAL SPENT   {money(total_spent)}      "
            f"REMAINING   {money(total_limit - total_spent)}"
        )

        if not budgets:
            self.budget_grid.addWidget(
                make_label(
                    "No budgets created yet. Select Set Budget to get started.",
                    "subtitle"
                ), 0, 0
            )
            return

        for index, budget in enumerate(budgets):
            limit = budget["limit_cents"]
            spent = budget["spent_cents"]
            percent = int(spent / limit * 100) if limit else 0

            card = make_card()
            box = QVBoxLayout(card)
            box.setContentsMargins(20, 18, 20, 18)
            box.setSpacing(10)

            top = QHBoxLayout()
            top.addWidget(make_label(budget["category"], "section"))
            top.addStretch()

            status = QLabel("Over budget" if percent > 100 else "On track")
            status.setObjectName(
                "statusDanger" if percent > 100 else "statusGood"
            )
            top.addWidget(status)
            box.addLayout(top)

            box.addWidget(make_label(money(spent), "title"))
            box.addWidget(
                make_label(f"of {money(limit)} monthly budget", "muted")
            )

            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(min(percent, 100))
            bar.setFormat(f"{percent}% used")
            if percent > 100:
                bar.setObjectName("overBudgetBar")
            box.addWidget(bar)

            box.addWidget(
                make_label(
                    f"{money(max(0, limit - spent))} remaining", "muted"
                )
            )

            self.budget_grid.addWidget(card, index // 2, index % 2)

    # -----------------------------------------------------
    # SAVINGS GOALS
    # -----------------------------------------------------

    def build_savings_page(self):
        scroll, page, layout = make_scroll_page()

        layout.addWidget(make_label("BUILD YOUR FUTURE", "eyebrow"))
        layout.addWidget(make_label("Savings Goals", "title"))
        layout.addWidget(
            make_label(
                "Small steps today. Bigger possibilities tomorrow.",
                "subtitle"
            )
        )

        self.savings_summary = QLabel()
        self.savings_summary.setObjectName("summaryCard")
        layout.addWidget(self.savings_summary)

        header = QHBoxLayout()
        header.addWidget(make_label("Your goals", "section"))
        header.addStretch()

        create_button = make_button("+ Create Goal", primary=True)
        create_button.clicked.connect(self.create_savings_goal)
        header.addWidget(create_button)
        layout.addLayout(header)

        self.savings_grid = QGridLayout()
        self.savings_grid.setSpacing(16)
        layout.addLayout(self.savings_grid)

        return scroll

    def create_savings_goal(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Create Savings Goal")
        form = QFormLayout(dialog)

        name = QLineEdit()
        name.setPlaceholderText("e.g. Emergency Fund")

        target = QDoubleSpinBox()
        target.setRange(0.01, 100000000)
        target.setPrefix("$ ")
        target.setDecimals(2)

        form.addRow("Goal name", name)
        form.addRow("Target amount", target)

        save = make_button("Create Goal", primary=True)
        save.clicked.connect(dialog.accept)
        form.addRow(save)

        if dialog.exec():
            try:
                self.finance_service.create_savings_goal(name.text(), target.value())
                self.refresh_savings()
            except Exception as error:
                QMessageBox.critical(self, "Savings error", str(error))

    def refresh_savings(self):
        if not hasattr(self, "savings_grid"):
            return

        self.clear_layout(self.savings_grid)
        goals = self.finance_service.get_savings_goals()

        total_saved = sum(g["saved_cents"] for g in goals)
        total_target = sum(g["target_cents"] for g in goals)
        completed = sum(
            1 for g in goals if g["saved_cents"] >= g["target_cents"]
        )

        self.savings_summary.setText(
            f"TOTAL SAVED   {money(total_saved)}      "
            f"TOTAL TARGETS   {money(total_target)}      "
            f"COMPLETED GOALS   {completed}"
        )

        if not goals:
            self.savings_grid.addWidget(
                make_label(
                    "You haven't created a savings goal yet.", "subtitle"
                ), 0, 0
            )
            return

        for index, goal in enumerate(goals):
            target = goal["target_cents"]
            saved = goal["saved_cents"]
            remaining = max(0, target - saved)
            percent = min(100, int(saved / target * 100))

            card = make_card()
            box = QVBoxLayout(card)
            box.setContentsMargins(20, 20, 20, 20)
            box.setSpacing(12)

            top = QHBoxLayout()
            top.addWidget(make_label(goal["name"], "section"))
            top.addStretch()

            status = QLabel(
                "COMPLETED" if percent >= 100 else "IN PROGRESS"
            )
            status.setObjectName(
                "statusGood" if percent >= 100 else "statusInfo"
            )
            top.addWidget(status)
            box.addLayout(top)

            box.addWidget(make_label(money(saved), "title"))
            box.addWidget(make_label(f"of {money(target)} target", "muted"))

            progress = QProgressBar()
            progress.setRange(0, 100)
            progress.setValue(percent)
            progress.setFormat(f"{percent}%")
            box.addWidget(progress)

            box.addWidget(
                make_label(f"{money(remaining)} remaining", "muted")
            )

            actions = QHBoxLayout()

            add_button = make_button("+ Add Savings", primary=True)
            add_button.clicked.connect(
                lambda checked=False, goal_id=goal["id"]:
                self.add_savings_to_goal(goal_id)
            )

            delete_button = make_button("Delete", danger=True)
            delete_button.clicked.connect(
                lambda checked=False, goal_id=goal["id"]:
                self.remove_savings_goal(goal_id)
            )

            actions.addWidget(add_button)
            actions.addWidget(delete_button)
            box.addLayout(actions)

            self.savings_grid.addWidget(card, index // 2, index % 2)

    def add_savings_to_goal(self, goal_id):
        amount, accepted = QInputDialog.getDouble(
            self, "Add Savings",
            "How much would you like to add?",
            10.00, 0.01, 100000000, 2
        )

        if accepted:
            try:
                self.finance_service.add_savings(goal_id, amount)
                self.refresh_savings()
            except Exception as error:
                QMessageBox.critical(self, "Savings error", str(error))

    def remove_savings_goal(self, goal_id):
        answer = QMessageBox.question(
            self, "Delete Savings Goal",
            "Are you sure you want to delete this goal?"
        )

        if answer == QMessageBox.StandardButton.Yes:
            self.finance_service.delete_savings_goal(goal_id)
            self.refresh_savings()

    # -----------------------------------------------------
    # REPORTS
    # -----------------------------------------------------

    def build_reports_page(self):
        scroll, page, layout = make_scroll_page()

        layout.addWidget(make_label("FINANCIAL INSIGHTS", "eyebrow"))
        layout.addWidget(make_label("Reports & Analytics", "title"))
        layout.addWidget(
            make_label(
                "Understand your financial habits and spending patterns.",
                "subtitle"
            )
        )

        self.report_month = QDateEdit()
        self.report_month.setDate(QDate.currentDate())
        self.report_month.setDisplayFormat("MMMM yyyy")
        self.report_month.setCalendarPopup(True)
        self.report_month.dateChanged.connect(self.refresh_reports)

        month_row = QHBoxLayout()
        month_row.addWidget(make_label("Reporting period", "subtitle"))
        month_row.addWidget(self.report_month)
        month_row.addStretch()
        layout.addLayout(month_row)

        self.report_summary = QLabel()
        self.report_summary.setObjectName("summaryCard")
        layout.addWidget(self.report_summary)

        charts = QGridLayout()
        charts.setSpacing(16)

        expense_card = make_card()
        expense_layout = QVBoxLayout(expense_card)
        self.expense_chart = FinancialChart()
        self.expense_chart.setMinimumHeight(340)
        expense_layout.addWidget(self.expense_chart)

        cash_card = make_card()
        cash_layout = QVBoxLayout(cash_card)
        self.report_cash_chart = FinancialChart()
        self.report_cash_chart.setMinimumHeight(340)
        cash_layout.addWidget(self.report_cash_chart)

        charts.addWidget(expense_card, 0, 0)
        charts.addWidget(cash_card, 0, 1)
        layout.addLayout(charts)

        return scroll

    def refresh_reports(self):
        if not hasattr(self, "report_month"):
            return

        month = self.report_month.date().toString("yyyy-MM")
        summary = self.finance_service.get_monthly_summary(month)

        self.report_summary.setText(
            f"INCOME   {money(summary['income'])}       "
            f"EXPENSES   {money(summary['expenses'])}       "
            f"BALANCE   {money(summary['balance'])}       "
            f"SAVINGS RATE   {summary['savings_rate']:.1f}%"
        )

        self.expense_chart.draw_expenses(
            self.finance_service.get_expense_breakdown(month)
        )
        self.report_cash_chart.draw_cash_flow(
            self.finance_service.get_monthly_trends(6)
        )

    # -----------------------------------------------------
    # SHARED REFRESH AND ACTIONS
    # -----------------------------------------------------

    @staticmethod
    def clear_layout(layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            child_layout = item.layout()

            if widget is not None:
                widget.deleteLater()
            elif child_layout is not None:
                FinSightApp.clear_layout(child_layout)

    def refresh_dashboard(self):
        summary = self.finance_service.get_financial_summary()
        self.dashboard_balance.setText(money(summary["balance"]))
        self.dashboard_income.setText(money(summary["income"]))
        self.dashboard_expenses.setText(money(summary["expenses"]))

        self.dashboard_chart.draw_cash_flow(
            self.finance_service.get_monthly_trends(6)
        )
        self.populate_transaction_table(
            self.recent_table, self.finance_service.get_transactions()[:5]
        )

    def refresh_all(self):
        self.refresh_dashboard()
        self.refresh_transactions()
        self.refresh_budgets()
        self.refresh_savings()
        self.refresh_reports()

    def open_transaction_dialog(self):
        dialog = TransactionDialog(self)

        if dialog.exec():
            try:
                data = dialog.get_data()
                self.finance_service.add_transaction(
                    description=data["description"],
                    category=data["category"],
                    transaction_type=data["transaction_type"],
                    amount_cents=int(round(data["amount"] * 100)),
                    transaction_date=data["transaction_date"]
                )
                self.refresh_all()
                QMessageBox.information(
                    self, "Success", "Transaction added successfully."
                )
            except Exception as error:
                QMessageBox.critical(self, "Transaction error", str(error))

    def delete_selected_transaction(self):
        table = (
            self.transactions_table
            if self.current_page == 1
            else self.recent_table
        )

        row = table.currentRow()
        if row < 0:
            QMessageBox.warning(
                self, "No selection",
                "Select a transaction first."
            )
            return

        transaction_id = int(table.item(row, 0).text())

        answer = QMessageBox.question(
            self, "Delete Transaction",
            "Are you sure you want to delete this transaction?"
        )

        if answer == QMessageBox.StandardButton.Yes:
            self.finance_service.delete_transaction(transaction_id)
            self.refresh_all()

    def export_transactions(self, export_format):
        """Export transactions to a user-selected file."""
        filters = {
            "json": "JSON files (*.json)",
            "xml": "XML files (*.xml)",
            "binary": "Binary files (*.dat)",
        }
        extensions = {"json": ".json", "xml": ".xml", "binary": ".dat"}
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Transactions",
            f"transactions{extensions[export_format]}",
            filters[export_format],
        )
        if not filename:
            return
        try:
            transactions = self.finance_service.get_transactions()
            exporters = {
                "json": export_json,
                "xml": export_xml,
                "binary": export_binary,
            }
            from pathlib import Path
            destination = Path(filename)
            exporters[export_format](transactions, filename=str(destination))
            logger.info("Exported %s transactions to %s", export_format, destination)
            QMessageBox.information(self, "Export complete", f"Transactions exported to:\n{destination}")
        except Exception as error:
            logger.exception("Transaction export failed")
            QMessageBox.critical(self, "Export error", str(error))

    def show_appearance(self):
        language, accepted = QInputDialog.getItem(
            self,
            "Appearance and language",
            "Interface language:",
            ["English", "Русский"],
            0 if self.current_language == "en" else 1,
            False,
        )
        if not accepted:
            return
        code = "ru" if language == "Русский" else "en"
        self.localization.load_language(code)
        self.current_language = code
        self.setWindowTitle(self.localization.get("app_title"))
        translated_keys = ["dashboard", "transactions", "budgets", "savings_goals", "reports"]
        for button, key in zip(self.nav_buttons, translated_keys):
            prefix = ["▦   ", "↔   ", "◫   ", "◎   ", "◷   "][translated_keys.index(key)]
            button.setText(prefix + self.localization.get(key))
        logger.info("Interface language changed to %s", code)

    # -----------------------------------------------------
    # GLOBAL STYLING
    # -----------------------------------------------------

    def apply_theme(self):
        self.setStyleSheet("""
            QMainWindow, QWidget#mainBackground {
                background-color: #0B1220;
                color: #F1F5F9;
                font-family: "Segoe UI";
                font-size: 10pt;
            }

            QScrollArea#pageScroll {
                background-color: #0B1220;
                border: none;
            }

            QWidget#pageContent {
                background-color: #0B1220;
            }

            QFrame#sidebar {
                background-color: #101A2C;
                border: none;
                border-right: 1px solid #29384D;
            }

            QLabel#logo {
                color: #2DD4BF;
                font-size: 27pt;
                font-weight: 800;
            }

            QLabel#sidebarCaption {
                color: #64748B;
                font-size: 8pt;
                font-weight: 700;
                letter-spacing: 1.5px;
            }

            QLabel#sidebarFooter {
                color: #64748B;
                font-size: 8pt;
                font-weight: 600;
            }

            QLabel#eyebrow {
                color: #2DD4BF;
                font-size: 8pt;
                font-weight: 800;
                letter-spacing: 1.5px;
            }

            QLabel#pageTitle {
                color: #F1F5F9;
                font-size: 23pt;
                font-weight: 750;
            }

            QLabel#subtitle, QLabel#muted {
                color: #94A3B8;
                font-size: 9pt;
            }

            QLabel#sectionTitle {
                color: #F1F5F9;
                font-size: 13pt;
                font-weight: 700;
            }

            QPushButton#navButton {
                background-color: transparent;
                color: #94A3B8;
                border: none;
                border-radius: 9px;
                text-align: left;
                padding: 11px 14px;
                font-size: 10pt;
                font-weight: 600;
            }

            QPushButton#navButton:hover {
                background-color: #1B2A40;
                color: #F1F5F9;
            }

            QPushButton#navButton[active="true"] {
                background-color: #173B43;
                color: #2DD4BF;
                border-left: 3px solid #2DD4BF;
            }

            QFrame#balanceCard {
                background-color: #14283A;
                border: 1px solid #24505A;
                border-radius: 16px;
            }

            QLabel#balanceAmount {
                color: #F8FAFC;
                font-size: 32pt;
                font-weight: 800;
                padding: 5px 0;
            }

            QFrame#metricCard {
                background-color: #172438;
                border: 1px solid #29384D;
                border-radius: 13px;
            }

            QLabel#metricCaption {
                color: #94A3B8;
                font-size: 8pt;
                font-weight: 700;
                letter-spacing: 1px;
            }

            QPushButton {
                background-color: #1E3046;
                color: #E2E8F0;
                border: 1px solid #34465D;
                border-radius: 8px;
                padding: 9px 14px;
                font-weight: 600;
            }

            QPushButton:hover {
                background-color: #293F58;
                border-color: #2DD4BF;
            }

            QPushButton#primaryButton {
                background-color: #2DD4BF;
                color: #082F32;
                border: none;
                font-weight: 800;
                padding: 11px 17px;
            }

            QPushButton#primaryButton:hover {
                background-color: #5EEAD4;
            }

            QPushButton#dangerButton {
                background-color: #3A202B;
                color: #FDA4AF;
                border: 1px solid #663341;
            }

            QPushButton#dangerButton:hover {
                background-color: #512938;
            }

            QTableWidget {
                background-color: #111D2D;
                alternate-background-color: #152236;
                color: #E2E8F0;
                border: 1px solid #29384D;
                border-radius: 10px;
                gridline-color: #29384D;
                selection-background-color: #174B50;
                selection-color: #F1F5F9;
            }

            QHeaderView::section {
                background-color: #172438;
                color: #94A3B8;
                border: none;
                border-bottom: 1px solid #34465D;
                padding: 12px 8px;
                font-size: 8pt;
                font-weight: 800;
            }

            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #223147;
            }

            QLineEdit, QComboBox, QDoubleSpinBox, QDateEdit {
                background-color: #111D2D;
                color: #F1F5F9;
                border: 1px solid #34465D;
                border-radius: 7px;
                padding: 9px;
                min-height: 22px;
            }

            QLineEdit:focus, QComboBox:focus,
            QDoubleSpinBox:focus, QDateEdit:focus {
                border: 1px solid #2DD4BF;
            }

            QComboBox QAbstractItemView {
                background-color: #172438;
                color: #F1F5F9;
                selection-background-color: #174B50;
            }

            QProgressBar {
                background-color: #243449;
                color: #F1F5F9;
                border: none;
                border-radius: 5px;
                text-align: center;
                min-height: 16px;
            }

            QProgressBar::chunk {
                background-color: #2DD4BF;
                border-radius: 5px;
            }

            QProgressBar#overBudgetBar::chunk {
                background-color: #FB7185;
            }

            QLabel#summaryCard {
                background-color: #172438;
                color: #2DD4BF;
                border: 1px solid #29384D;
                border-radius: 10px;
                padding: 16px;
                font-size: 11pt;
                font-weight: 700;
            }

            QLabel#statusGood {
                color: #34D399;
                background-color: #12372F;
                border-radius: 6px;
                padding: 5px 8px;
                font-size: 8pt;
                font-weight: 700;
            }

            QLabel#statusDanger {
                color: #FB7185;
                background-color: #3A202B;
                border-radius: 6px;
                padding: 5px 8px;
                font-size: 8pt;
                font-weight: 700;
            }

            QLabel#statusInfo {
                color: #2DD4BF;
                background-color: #173B43;
                border-radius: 6px;
                padding: 5px 8px;
                font-size: 8pt;
                font-weight: 700;
            }

            QDialog {
                background-color: #0B1220;
                color: #F1F5F9;
            }

            QScrollBar:vertical {
                background-color: #101A2C;
                width: 10px;
                margin: 0;
            }

            QScrollBar::handle:vertical {
                background-color: #34465D;
                border-radius: 5px;
                min-height: 25px;
            }
        """)


if __name__ == "__main__":
    try:
        initialize_database()
    except Exception:
        logger.exception("Database initialization failed")
        raise

    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    try:
        window = FinSightApp()
        window.show()
        logger.info("FinSight window displayed")
        sys.exit(app.exec())
    except Exception:
        logger.exception("Unhandled application startup/runtime error")
        raise
