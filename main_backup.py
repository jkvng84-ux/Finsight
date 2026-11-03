
import sys
from datetime import date

from PySide6.QtCore import Qt, QDate, QSettings
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame, QGridLayout, QDialog,
    QLineEdit, QComboBox, QDoubleSpinBox, QDateEdit, QFormLayout,
    QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QInputDialog, QProgressBar
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

from database import (
    initialize_database,
    add_transaction,
    get_all_transactions,
    delete_transaction,
    get_financial_summary,
    set_monthly_budget,
    get_monthly_budgets,
    get_monthly_summary,
    get_expense_breakdown,
    get_monthly_trends,
    create_savings_goal,
    get_savings_goals,
    add_savings,
    delete_savings_goal
)


CATEGORIES = [
    "Food", "Transport", "Housing", "Utilities",
    "Entertainment", "Shopping", "Health",
    "Education", "Salary", "Other"
]


def money(cents):
    return f"${cents / 100:,.2f}"


class TransactionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Transaction")
        self.setMinimumWidth(350)

        layout = QFormLayout(self)

        self.description = QLineEdit()

        self.category = QComboBox()
        self.category.addItems(CATEGORIES)

        self.transaction_type = QComboBox()
        self.transaction_type.addItems(["Expense", "Income"])

        self.amount = QDoubleSpinBox()
        self.amount.setRange(0.01, 100000000)
        self.amount.setPrefix("$")
        self.amount.setDecimals(2)

        self.transaction_date = QDateEdit()
        self.transaction_date.setDate(QDate.currentDate())
        self.transaction_date.setCalendarPopup(True)

        layout.addRow("Description:", self.description)
        layout.addRow("Category:", self.category)
        layout.addRow("Type:", self.transaction_type)
        layout.addRow("Amount:", self.amount)
        layout.addRow("Date:", self.transaction_date)

        save_button = QPushButton("Save Transaction")
        save_button.clicked.connect(self.accept)
        layout.addRow(save_button)

    def get_data(self):
        return {
            "description": self.description.text(),
            "category": self.category.currentText(),
            "transaction_type": self.transaction_type.currentText().lower(),
            "amount": self.amount.value(),
            "transaction_date": self.transaction_date.date().toString("yyyy-MM-dd")
        }


class BudgetDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Monthly Budgets")
        self.setMinimumSize(650, 420)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.category = QComboBox()
        self.category.addItems(CATEGORIES)

        self.amount = QDoubleSpinBox()
        self.amount.setRange(0.01, 100000000)
        self.amount.setPrefix("$")
        self.amount.setDecimals(2)

        form.addRow("Category:", self.category)
        form.addRow("Monthly limit:", self.amount)

        save_button = QPushButton("Save Budget")
        save_button.clicked.connect(self.save_budget)

        layout.addLayout(form)
        layout.addWidget(save_button)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([
            "Category", "Budget", "Spent", "Remaining", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        layout.addWidget(self.table)

        self.refresh_table()

    def save_budget(self):
        try:
            month = date.today().strftime("%Y-%m")
            set_monthly_budget(
                self.category.currentText(),
                self.amount.value(),
                month
            )
            self.refresh_table()
            QMessageBox.information(self, "Saved", "Budget saved successfully.")
        except Exception as error:
            QMessageBox.critical(self, "Error", str(error))

    def refresh_table(self):
        month = date.today().strftime("%Y-%m")
        budgets = get_monthly_budgets(month)

        self.table.setRowCount(len(budgets))

        for row, budget in enumerate(budgets):
            limit = budget["limit_cents"]
            spent = budget["spent_cents"]
            remaining = limit - spent
            status = "Over budget" if spent > limit else "On track"

            values = [
                budget["category"],
                money(limit),
                money(spent),
                money(remaining),
                status
            ]

            for column, value in enumerate(values):
                self.table.setItem(
                    row, column, QTableWidgetItem(str(value))
                )


class ReportsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("FinSight - Financial Reports")
        self.setMinimumSize(1050, 750)

        self.dark_mode = parent.dark_mode if parent else True

        layout = QVBoxLayout(self)
        header = QHBoxLayout()

        title = QLabel("Financial Analytics")
        title.setStyleSheet("font-size: 23px; font-weight: bold;")

        self.month_picker = QDateEdit()
        self.month_picker.setDate(QDate.currentDate())
        self.month_picker.setDisplayFormat("MMMM yyyy")
        self.month_picker.setCalendarPopup(True)
        self.month_picker.dateChanged.connect(self.refresh_reports)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(QLabel("Reporting month:"))
        header.addWidget(self.month_picker)
        layout.addLayout(header)

        self.summary_layout = QGridLayout()

        self.income_label = QLabel()
        self.expenses_label = QLabel()
        self.balance_label = QLabel()
        self.savings_label = QLabel()

        for label in (
            self.income_label, self.expenses_label,
            self.balance_label, self.savings_label
        ):
            label.setStyleSheet(
                "font-size: 17px; font-weight: bold; padding: 12px;"
                "border: 1px solid #777; border-radius: 8px;"
            )

        self.summary_layout.addWidget(self.income_label, 0, 0)
        self.summary_layout.addWidget(self.expenses_label, 0, 1)
        self.summary_layout.addWidget(self.balance_label, 1, 0)
        self.summary_layout.addWidget(self.savings_label, 1, 1)
        layout.addLayout(self.summary_layout)

        self.figure = Figure(figsize=(10, 6))
        self.canvas = FigureCanvasQTAgg(self.figure)
        layout.addWidget(self.canvas)

        self.refresh_reports()

    def refresh_reports(self):
        month = self.month_picker.date().toString("yyyy-MM")

        summary = get_monthly_summary(month)
        breakdown = get_expense_breakdown(month)
        trends = get_monthly_trends(6)

        self.income_label.setText(
            f"Monthly income: {money(summary['income'])}"
        )
        self.expenses_label.setText(
            f"Monthly expenses: {money(summary['expenses'])}"
        )
        self.balance_label.setText(
            f"Monthly balance: {money(summary['balance'])}"
        )
        self.savings_label.setText(
            f"Savings rate: {summary['savings_rate']:.1f}%"
        )

        self.draw_charts(breakdown, trends)

    def draw_charts(self, breakdown, trends):
        self.figure.clear()

        text_color = "#eeeeee" if self.dark_mode else "#222222"
        background = "#20232b" if self.dark_mode else "#ffffff"
        self.figure.set_facecolor(background)

        pie_axis = self.figure.add_subplot(2, 2, 1)
        trend_axis = self.figure.add_subplot(2, 1, 2)

        pie_axis.set_facecolor(background)
        trend_axis.set_facecolor(background)

        if breakdown:
            labels = [item["category"] for item in breakdown]
            values = [item["total_cents"] / 100 for item in breakdown]

            pie_axis.pie(
                values,
                labels=labels,
                autopct="%1.1f%%",
                startangle=90,
                textprops={"color": text_color}
            )
            pie_axis.set_title(
                "Expense Breakdown by Category",
                color=text_color
            )
        else:
            pie_axis.text(
                0.5, 0.5, "No expense data for this month",
                ha="center", va="center", color=text_color
            )
            pie_axis.set_title("Expense Breakdown", color=text_color)

        months = [item["month"] for item in trends]
        incomes = [item["income"] / 100 for item in trends]
        expenses = [item["expenses"] / 100 for item in trends]

        if months:
            positions = list(range(len(months)))
            width = 0.35

            trend_axis.bar(
                [position - width / 2 for position in positions],
                incomes, width, label="Income"
            )
            trend_axis.bar(
                [position + width / 2 for position in positions],
                expenses, width, label="Expenses"
            )

            trend_axis.set_xticks(positions)
            trend_axis.set_xticklabels(months)
            trend_axis.legend()
            trend_axis.grid(axis="y", alpha=0.2)
        else:
            trend_axis.text(
                0.5, 0.5, "No monthly transaction data yet",
                ha="center", va="center", color=text_color
            )

        trend_axis.set_title(
            "Income vs Expenses - Recent Months",
            color=text_color
        )
        trend_axis.set_ylabel("Amount ($)", color=text_color)
        trend_axis.tick_params(colors=text_color)
        pie_axis.tick_params(colors=text_color)

        for axis in (pie_axis, trend_axis):
            for spine in axis.spines.values():
                spine.set_color(text_color)

        self.figure.tight_layout()
        self.canvas.draw()


class SavingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("FinSight - Savings Goals")
        self.setMinimumSize(850, 550)

        layout = QVBoxLayout(self)

        heading = QLabel("Your Savings Goals")
        heading.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(heading)

        description = QLabel(
            "Set targets, add money, and track your progress."
        )
        layout.addWidget(description)

        self.total_label = QLabel()
        self.total_label.setStyleSheet(
            "font-size: 17px; font-weight: bold; padding: 10px;"
        )
        layout.addWidget(self.total_label)

        buttons = QHBoxLayout()

        create_button = QPushButton("+ Create New Goal")
        create_button.clicked.connect(self.create_goal)

        add_button = QPushButton("Add Savings")
        add_button.clicked.connect(self.add_money)

        delete_button = QPushButton("Delete Goal")
        delete_button.clicked.connect(self.delete_goal)

        buttons.addWidget(create_button)
        buttons.addWidget(add_button)
        buttons.addWidget(delete_button)

        layout.addLayout(buttons)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels([
            "Goal", "Target", "Saved", "Remaining", "Progress", "Created"
        ])
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.table)

        self.refresh_goals()

    def refresh_goals(self):
        goals = get_savings_goals()

        self.table.setRowCount(len(goals))

        total_saved = sum(goal["saved_cents"] for goal in goals)
        total_target = sum(goal["target_cents"] for goal in goals)

        self.total_label.setText(
            f"Total saved: {money(total_saved)}    |    "
            f"Combined targets: {money(total_target)}"
        )

        for row, goal in enumerate(goals):
            target = goal["target_cents"]
            saved = goal["saved_cents"]
            remaining = max(0, target - saved)

            progress = min(100, int(saved / target * 100))

            values = [
                goal["name"],
                money(target),
                money(saved),
                money(remaining),
                "",
                goal["created_date"]
            ]

            for column, value in enumerate(values):
                self.table.setItem(
                    row, column, QTableWidgetItem(str(value))
                )

            progress_bar = QProgressBar()
            progress_bar.setRange(0, 100)
            progress_bar.setValue(progress)
            progress_bar.setFormat(f"{progress}%")
            self.table.setCellWidget(row, 4, progress_bar)

    def create_goal(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Create Savings Goal")
        dialog.setMinimumWidth(350)

        form = QFormLayout(dialog)

        name_input = QLineEdit()
        name_input.setPlaceholderText("e.g. New Laptop")

        target_input = QDoubleSpinBox()
        target_input.setRange(0.01, 100000000)
        target_input.setPrefix("$")
        target_input.setDecimals(2)

        form.addRow("Goal name:", name_input)
        form.addRow("Target amount:", target_input)

        save_button = QPushButton("Create Goal")
        save_button.clicked.connect(dialog.accept)
        form.addRow(save_button)

        if dialog.exec():
            try:
                create_savings_goal(
                    name_input.text(),
                    target_input.value()
                )
                self.refresh_goals()
                QMessageBox.information(
                    self, "Success", "Savings goal created."
                )
            except Exception as error:
                QMessageBox.critical(self, "Error", str(error))

    def selected_goal_id(self):
        row = self.table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self, "No selection",
                "Please select a savings goal first."
            )
            return None

        return get_savings_goals()[row]["id"]

    def add_money(self):
        goal_id = self.selected_goal_id()

        if goal_id is None:
            return

        amount, accepted = QInputDialog.getDouble(
            self,
            "Add Savings",
            "How much would you like to add?",
            10.00,
            0.01,
            100000000,
            2
        )

        if accepted:
            try:
                add_savings(goal_id, amount)
                self.refresh_goals()
                QMessageBox.information(
                    self, "Success", "Savings added successfully."
                )
            except Exception as error:
                QMessageBox.critical(self, "Error", str(error))

    def delete_goal(self):
        goal_id = self.selected_goal_id()

        if goal_id is None:
            return

        answer = QMessageBox.question(
            self,
            "Delete Goal",
            "Are you sure you want to delete this savings goal?"
        )

        if answer == QMessageBox.StandardButton.Yes:
            delete_savings_goal(goal_id)
            self.refresh_goals()


class FinSightApp(QMainWindow):
    def __init__(self):
        super().__init__()

        initialize_database()

        self.settings = QSettings("FinSight", "FinSightApp")
        self.dark_mode = self.settings.value(
            "dark_mode", True, type=bool
        )

        self.setWindowTitle("FinSight - Personal Finance Manager")
        self.setMinimumSize(950, 650)
        self.resize(1200, 780)

        self.build_interface()
        self.apply_theme()
        self.refresh_dashboard()

    def build_interface(self):
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)

        sidebar = QFrame()
        sidebar.setFixedWidth(190)
        sidebar_layout = QVBoxLayout(sidebar)

        logo = QLabel("FinSight")
        logo.setStyleSheet("font-size: 25px; font-weight: bold;")
        sidebar_layout.addWidget(logo)

        navigation = [
            ("Dashboard", self.refresh_dashboard),
            ("Transactions", self.refresh_dashboard),
            ("Budgets", self.open_budgets),
            ("Reports", self.open_reports),
            ("Savings", self.open_savings),
            ("Settings", self.toggle_theme)
        ]

        for name, action in navigation:
            button = QPushButton(name)
            button.setMinimumHeight(42)
            button.clicked.connect(action)
            sidebar_layout.addWidget(button)

        sidebar_layout.addStretch()
        main_layout.addWidget(sidebar)

        content = QWidget()
        content_layout = QVBoxLayout(content)

        header = QHBoxLayout()

        title = QLabel("Financial Overview")
        title.setStyleSheet("font-size: 25px; font-weight: bold;")

        add_button = QPushButton("+ Add Transaction")
        add_button.clicked.connect(self.open_transaction_dialog)

        theme_button = QPushButton("Toggle Theme")
        theme_button.clicked.connect(self.toggle_theme)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(add_button)
        header.addWidget(theme_button)

        content_layout.addLayout(header)

        cards = QGridLayout()

        self.balance_label = QLabel()
        self.income_label = QLabel()
        self.expenses_label = QLabel()

        card_labels = [
            ("Total Balance", self.balance_label),
            ("Total Income", self.income_label),
            ("Total Expenses", self.expenses_label)
        ]

        for column, (heading, value_label) in enumerate(card_labels):
            card = QFrame()
            card.setFrameShape(QFrame.Shape.StyledPanel)
            card_layout = QVBoxLayout(card)

            heading_label = QLabel(heading)
            heading_label.setStyleSheet("font-size: 14px;")
            value_label.setStyleSheet(
                "font-size: 23px; font-weight: bold;"
            )

            card_layout.addWidget(heading_label)
            card_layout.addWidget(value_label)
            cards.addWidget(card, 0, column)

        content_layout.addLayout(cards)

        table_heading = QLabel("Transactions")
        table_heading.setStyleSheet(
            "font-size: 19px; font-weight: bold; margin-top: 10px;"
        )
        content_layout.addWidget(table_heading)

        self.transaction_table = QTableWidget(0, 6)
        self.transaction_table.setHorizontalHeaderLabels([
            "ID", "Description", "Category",
            "Type", "Amount", "Date"
        ])

        self.transaction_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        content_layout.addWidget(self.transaction_table)

        delete_button = QPushButton("Delete Selected Transaction")
        delete_button.clicked.connect(self.delete_selected_transaction)
        content_layout.addWidget(delete_button)

        main_layout.addWidget(content)

    def refresh_dashboard(self):
        summary = get_financial_summary()

        self.balance_label.setText(money(summary["balance"]))
        self.income_label.setText(money(summary["income"]))
        self.expenses_label.setText(money(summary["expenses"]))

        transactions = get_all_transactions()
        self.transaction_table.setRowCount(len(transactions))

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
                self.transaction_table.setItem(
                    row, column, QTableWidgetItem(str(value))
                )

    def open_transaction_dialog(self):
        dialog = TransactionDialog(self)

        if dialog.exec():
            try:
                add_transaction(**dialog.get_data())
                self.refresh_dashboard()
                QMessageBox.information(
                    self, "Success", "Transaction added successfully."
                )
            except Exception as error:
                QMessageBox.critical(self, "Error", str(error))

    def delete_selected_transaction(self):
        row = self.transaction_table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self, "No selection",
                "Please select a transaction first."
            )
            return

        transaction_id = int(
            self.transaction_table.item(row, 0).text()
        )

        answer = QMessageBox.question(
            self,
            "Confirm deletion",
            "Are you sure you want to delete this transaction?"
        )

        if answer == QMessageBox.StandardButton.Yes:
            delete_transaction(transaction_id)
            self.refresh_dashboard()

    def open_budgets(self):
        dialog = BudgetDialog(self)
        dialog.exec()

    def open_reports(self):
        dialog = ReportsDialog(self)
        dialog.exec()

    def open_savings(self):
        dialog = SavingsDialog(self)
        dialog.exec()

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.settings.setValue("dark_mode", self.dark_mode)
        self.apply_theme()

    def apply_theme(self):
        if self.dark_mode:
            self.setStyleSheet("""
                QMainWindow, QWidget {
                    background-color: #20232b;
                    color: #eeeeee;
                }
                QFrame {
                    border: 1px solid #444b58;
                    border-radius: 8px;
                }
                QPushButton {
                    background-color: #343a46;
                    color: white;
                    padding: 9px;
                    border-radius: 5px;
                }
                QPushButton:hover {
                    background-color: #465064;
                }
                QLineEdit, QComboBox, QDoubleSpinBox,
                QDateEdit, QTableWidget {
                    background-color: #292e38;
                    color: white;
                    padding: 5px;
                    border: 1px solid #505968;
                }
                QProgressBar {
                    border: 1px solid #777;
                    border-radius: 4px;
                    text-align: center;
                }
                QProgressBar::chunk {
                    background-color: #36a675;
                }
            """)
        else:
            self.setStyleSheet("""
                QMainWindow, QWidget {
                    background-color: #f5f6fa;
                    color: #222222;
                }
                QFrame {
                    border: 1px solid #d5d8df;
                    border-radius: 8px;
                }
                QPushButton {
                    background-color: #e2e6ee;
                    color: #222222;
                    padding: 9px;
                    border-radius: 5px;
                }
                QPushButton:hover {
                    background-color: #cbd3e1;
                }
                QLineEdit, QComboBox, QDoubleSpinBox,
                QDateEdit, QTableWidget {
                    background-color: white;
                    color: #222222;
                    padding: 5px;
                    border: 1px solid #c5cad3;
                }
                QProgressBar {
                    border: 1px solid #777;
                    border-radius: 4px;
                    text-align: center;
                }
                QProgressBar::chunk {
                    background-color: #36a675;
                }
            """)


if __name__ == "__main__":
    initialize_database()

    app = QApplication(sys.argv)
    window = FinSightApp()
    window.show()

    sys.exit(app.exec())
