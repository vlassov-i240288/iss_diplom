from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QMessageBox
import pandas as pd
import numpy as np
from mpl_canvas import MplCanvas

# ----------------- Вкладка Аналитика -----------------
class AnalyticsTab(QWidget):
    def __init__(self, get_data_callable):
        super().__init__()
        self.get_data = get_data_callable
        layout = QVBoxLayout(self)

        top = QHBoxLayout()
        self.btn_refresh = QPushButton("Обновить данные")
        top.addWidget(self.btn_refresh)
        self.btn_refresh.clicked.connect(self.refresh)
        layout.addLayout(top)

        # Canvas
        self.canvas = MplCanvas(width=6, height=4, dpi=100)
        layout.addWidget(self.canvas)

        # Info label
        self.info_label = QLabel("")
        layout.addWidget(self.info_label)
        self.refresh()

    def refresh(self):
        try:
            sales, purchases, services, payroll, stock = self.get_data()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))
            return
        try:
            df = sales.copy()
            df["date"] = pd.to_datetime(df["date"], errors="coerce")
            df = df.dropna(subset=["date"])
            series = df.groupby(df["date"].dt.to_period("M"))["amount"].sum()
            if series.empty:
                self.canvas.axes.clear()
                self.canvas.axes.text(0.5, 0.5, "Нет данных для аналитики", ha="center")
                self.canvas.draw()
                self.info_label.setText("")
                return
            series.index = series.index.to_timestamp()
            x = np.arange(len(series))
            y = series.values.astype(float)
            coef = np.polyfit(x, y, 1)
            poly = np.poly1d(coef)
            y_fit = poly(x)
            next_x = len(x)
            next_y = float(poly(next_x))

            self.canvas.axes.clear()
            self.canvas.axes.plot(series.index, y, marker='o', label="Факт")
            self.canvas.axes.plot(series.index, y_fit, linestyle='--', label="Тренд")
            next_month = (series.index[-1] + pd.DateOffset(months=1)).to_pydatetime()
            self.canvas.axes.scatter([next_month], [next_y], marker='o')
            self.canvas.axes.annotate(f"Прогноз: {next_y:.0f}", (next_month, next_y), textcoords="offset points", xytext=(5,5))
            self.canvas.axes.set_title("Продажи — факт и линейный прогноз на след. месяц")
            self.canvas.axes.legend()
            self.canvas.draw()

            self.info_label.setText(f"Прогноз на {next_month.strftime('%Y-%m')}: {next_y:.2f}")
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Ошибка аналитики", str(e))