from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTableWidget, QTableWidgetItem, QMessageBox, QLineEdit
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from mpl_canvas import MplCanvas
import traceback

# ----------------- Вкладка Рекомендации по закупкам -----------------
class RecommendationsTab(QWidget):
    def __init__(self, get_data_callable):
        super().__init__()
        self.get_data = get_data_callable
        layout = QVBoxLayout(self)

        # Заголовок
        title = QLabel("Рекомендации по закупкам")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        layout.addWidget(title)

        # Кнопка и параметры
        controls = QHBoxLayout()
        self.btn_generate = QPushButton("Сформировать рекомендации")
        self.days_input = QLineEdit("30")
        self.days_input.setFixedWidth(50)
        self.k_input = QLineEdit("1.5")
        self.k_input.setFixedWidth(50)
        controls.addWidget(QLabel("Период анализа (дни):"))
        controls.addWidget(self.days_input)
        controls.addWidget(QLabel("Коэффициент запаса (k):"))
        controls.addWidget(self.k_input)
        controls.addWidget(self.btn_generate)
        layout.addLayout(controls)

        # Таблица рекомендаций
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Товар", "Остаток", "Минимальный запас", "Рекомендация"])
        self.table.setEditTriggers(self.table.NoEditTriggers)
        self.table.setSortingEnabled(True)
        layout.addWidget(self.table)

        # График
        self.canvas = MplCanvas(width=6, height=4, dpi=100)
        layout.addWidget(self.canvas)

        # Сигналы
        self.btn_generate.clicked.connect(self.generate_recommendations)

    def generate_recommendations(self):
        try:
            sales, _, _, _, stock = self.get_data()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))
            return

        try:
            # Получаем параметры
            try:
                days = int(self.days_input.text())
                k = float(self.k_input.text())
                if days <= 0 or k <= 0:
                    raise ValueError("Параметры должны быть положительными")
            except ValueError as e:
                QMessageBox.warning(self, "Ошибка ввода", f"Некорректные параметры: {e}")
                return

            # Анализ продаж за последние N дней
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=days)
            sales["date"] = pd.to_datetime(sales["date"], errors="coerce")
            mask = (sales["date"].dt.date >= start_date) & (sales["date"].dt.date <= end_date)
            recent_sales = sales[mask]

            # Средние продажи по товарам
            avg_sales = recent_sales.groupby("product")["amount"].sum() / days
            min_stock = (avg_sales * k).round()  # Округляем минимальный запас

            # Сравнение с текущими остатками
            stock = stock.set_index("product")
            recommendations = []
            for product in stock.index:
                current_stock = stock.loc[product, "amount"]
                min_required = min_stock.get(product, 0.0)
                if current_stock < min_required:
                    to_buy = int(round(max(0, min_required - current_stock)))
                    recommendation = f"Закупить {to_buy} ед."
                else:
                    recommendation = "Достаточно"
                recommendations.append({
                    "Товар": product,
                    "Остаток": round(current_stock),
                    "Минимальный запас": round(min_required),
                    "Рекомендация": recommendation
                })

            # Отображение в таблице
            df = pd.DataFrame(recommendations)
            self.table.setRowCount(len(df))
            for i, row in df.iterrows():
                for j, col in enumerate(df.columns):
                    item = QTableWidgetItem(str(row[col]))
                    if col in ["Остаток", "Минимальный запас"]:
                        item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                    self.table.setItem(i, j, item)
            self.table.resizeColumnsToContents()

            # Визуализация
            self.canvas.axes.clear()
            products = df["Товар"]
            current = df["Остаток"]
            minimum = df["Минимальный запас"]
            x = np.arange(len(products))
            width = 0.35
            self.canvas.axes.bar(x - width/2, current, width, label="Остаток", color="skyblue")
            self.canvas.axes.bar(x + width/2, minimum, width, label="Минимальный запас", color="salmon")
            self.canvas.axes.set_xticks(x)
            self.canvas.axes.set_xticklabels(products, ha="center")
            self.canvas.axes.set_title("Остатки vs Минимальные уровни")
            self.canvas.axes.legend()
            self.canvas.draw()

            QMessageBox.information(self, "Рекомендации", "Рекомендации сформированы")
        except Exception as e:
            traceback.print_exc()
            QMessageBox.critical(self, "Ошибка формирования рекомендаций", str(e))