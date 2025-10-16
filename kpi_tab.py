from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QPushButton, QMessageBox, QTableWidgetItem
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
import pandas as pd
import numpy as np
import traceback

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

        self.rp_label = QLabel("")  # Новый лейбл для рентабельности продаж
        self.rp_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.rp_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.rp_label)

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

            # KPI эффективности
            denom = (total_purchases + total_payroll)
            kpi = (total_sales + total_services) / denom if denom != 0 else float("inf")
            kpi_text = f"{kpi:.2f}" if np.isfinite(kpi) else "∞"
            if not np.isfinite(kpi):
                kpi_color = "gray"
                kpi_status = "Нет данных для расчёта"
            elif kpi > 1:
                kpi_color = "green"
                kpi_status = "Компания эффективна"
            elif 0.9 <= kpi <= 1.1:
                kpi_color = "orange"
                kpi_status = "Компания работает в ноль"
            else:
                kpi_color = "red"
                kpi_status = "Компания убыточна"
            self.kpi_label.setText(f"KPI эффективности: {kpi_text}\n{kpi_status}")
            self.kpi_label.setStyleSheet(f"color: {kpi_color};")

            # Рентабельность продаж
            revenue = total_sales + total_services
            costs = total_purchases + total_payroll
            rp = ((revenue - costs) / revenue * 100) if revenue != 0 else float("inf")
            rp_text = f"{rp:.2f}%" if np.isfinite(rp) else "∞"
            if not np.isfinite(rp):
                rp_color = "gray"
                rp_status = "Нет данных для расчёта"
            elif rp > 15:
                rp_color = "green"
                rp_status = "Высокая рентабельность"
            elif 5 <= rp <= 15:
                rp_color = "orange"
                rp_status = "Нормальная рентабельность"
            else:
                rp_color = "red"
                rp_status = "Низкая рентабельность"
            self.rp_label.setText(f"Рентабельность продаж: {rp_text}\n{rp_status}")
            self.rp_label.setStyleSheet(f"color: {rp_color};")

            # Таблица деталей
            data = [
                ("Продажи товаров", f"{total_sales:.2f}"),
                ("Стоимость услуг", f"{total_services:.2f}"),
                ("Закупки", f"{total_purchases:.2f}"),
                ("Начисления сотрудникам", f"{total_payroll:.2f}"),
                ("KPI эффективности", f"{kpi_text}"),
                ("Рентабельность продаж", f"{rp_text}")
            ]
            self.details_table.setRowCount(len(data))
            for i, (k, v) in enumerate(data):
                self.details_table.setItem(i, 0, QTableWidgetItem(k))
                self.details_table.setItem(i, 1, QTableWidgetItem(v))
            self.details_table.resizeColumnsToContents()
        except Exception as e:
            traceback.print_exc()
            QMessageBox.critical(self, "Ошибка KPI", str(e))