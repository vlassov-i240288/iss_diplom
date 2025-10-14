from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QPushButton, QMessageBox, QTableWidgetItem
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
import pandas as pd
import numpy as np

# ----------------- Вкладка KPI -----------------
class KpiTab(QWidget):
    def __init__(self, get_data_callable):
        super().__init__()
        self.get_data = get_data_callable
        layout = QVBoxLayout(self)
        title = QLabel("KPI — оценка эффективности")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        layout.addWidget(title)

        self.kpi_label = QLabel("")
        self.kpi_label.setFont(QFont("Segoe UI", 20, QFont.Bold))
        self.kpi_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.kpi_label)

        self.details_table = QTableWidget()
        self.details_table.setColumnCount(2)
        self.details_table.setHorizontalHeaderLabels(["Показатель", "Значение"])
        self.details_table.setEditTriggers(self.details_table.NoEditTriggers)
        layout.addWidget(self.details_table)

        self.btn_refresh = QPushButton("Обновить KPI")
        layout.addWidget(self.btn_refresh)
        self.btn_refresh.clicked.connect(self.refresh)

        self.refresh()

    def refresh(self):
        try:
            sales, purchases, services, payroll, stock = self.get_data()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))
            return
        try:
            total_sales = float(sales["amount"].sum()) if not sales.empty else 0.0
            total_services = float(services["amount"].sum()) if not services.empty else 0.0
            total_purchases = float(purchases["amount"].sum()) if not purchases.empty else 0.0
            total_payroll = float(payroll["amount"].sum()) if not payroll.empty else 0.0
            denom = (total_purchases + total_payroll)
            kpi = (total_sales + total_services) / denom if denom != 0 else float("inf")
            kpi_text = f"{kpi:.2f}" if np.isfinite(kpi) else "∞"
            if not np.isfinite(kpi):
                color = "gray"
                status = "Нет данных для расчёта"
            elif kpi > 1:
                color = "green"
                status = "Компания эффективна"
            elif 0.9 <= kpi <= 1.1:
                color = "orange"
                status = "Компания работает в ноль"
            else:
                color = "red"
                status = "Компания убыточна"

            self.kpi_label.setText(f"KPI: {kpi_text}\n{status}")
            self.kpi_label.setStyleSheet(f"color: {color};")

            data = [
                ("Продажи товаров", f"{total_sales:.2f}"),
                ("Стоимость услуг", f"{total_services:.2f}"),
                ("Закупки", f"{total_purchases:.2f}"),
                ("Начисления сотрудникам", f"{total_payroll:.2f}"),
                ("Формула", " (Продажи + Услуги) / (Закупки + ФОТ) ")
            ]
            self.details_table.setRowCount(len(data))
            for i, (k, v) in enumerate(data):
                self.details_table.setItem(i, 0, QTableWidgetItem(k))
                self.details_table.setItem(i, 1, QTableWidgetItem(v))
            self.details_table.resizeColumnsToContents()
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Ошибка KPI", str(e))