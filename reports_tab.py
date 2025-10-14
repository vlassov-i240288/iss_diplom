from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QDateEdit, QPushButton, QTableWidget, QTableWidgetItem, QFileDialog, QMessageBox
from PyQt5.QtCore import Qt, QDate
import pandas as pd
import numpy as np
from datetime import date, timedelta

# ----------------- Вкладка Отчёты -----------------
class ReportsTab(QWidget):
    def __init__(self, get_data_callable):
        super().__init__()
        self.get_data = get_data_callable
        layout = QVBoxLayout(self)

        controls = QHBoxLayout()
        self.period_combo = QComboBox()
        self.period_combo.addItems(["Месяц", "Квартал", "Год", "Произвольный период"])
        controls.addWidget(QLabel("Период:"))
        controls.addWidget(self.period_combo)

        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(QDate.currentDate().addMonths(-6))
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(QDate.currentDate())
        controls.addWidget(QLabel("От:"))
        controls.addWidget(self.date_from)
        controls.addWidget(QLabel("До:"))
        controls.addWidget(self.date_to)

        self.btn_generate = QPushButton("Сформировать")
        self.btn_export = QPushButton("Экспорт в Excel/CSV")
        controls.addWidget(self.btn_generate)
        controls.addWidget(self.btn_export)
        layout.addLayout(controls)

        # Поясняющий лейбл — показывает реальный период, который используется
        self.period_info = QLabel("")
        self.period_info.setStyleSheet("color: #333; font-style: italic;")
        layout.addWidget(self.period_info)

        self.table = QTableWidget()
        self.table.setSortingEnabled(True)
        layout.addWidget(self.table)

        self.btn_generate.clicked.connect(self.generate_report)
        self.btn_export.clicked.connect(self.export_report)

        self.last_df = None

    def _compute_period(self):
        """Возвращает (start_date, end_date, description) согласно выбранному периоду."""
        mode = self.period_combo.currentText()
        d_from = self.date_from.date().toPyDate()
        d_to = self.date_to.date().toPyDate()

        # Месяц: используем месяц из date_from
        if mode == "Месяц":
            start = date(d_from.year, d_from.month, 1)
            # конец месяца: первый день следующего месяца минус 1 день
            if d_from.month == 12:
                end = date(d_from.year, 12, 31)
            else:
                end = date(d_from.year, d_from.month + 1, 1) - timedelta(days=1)
            desc = f"Месяц: {start.strftime('%Y-%m')}"
            return start, end, desc

        # Квартал: квартал содержащий date_from
        if mode == "Квартал":
            q = (d_from.month - 1) // 3
            start_month = q * 3 + 1
            start = date(d_from.year, start_month, 1)
            end_month = start_month + 2
            if end_month == 12:
                end = date(d_from.year, 12, 31)
            else:
                end = date(d_from.year, end_month + 1, 1) - timedelta(days=1)
            desc = f"Квартал {q+1} {d_from.year}"
            return start, end, desc

        # Год: используем год из date_from
        if mode == "Год":
            start = date(d_from.year, 1, 1)
            end = date(d_from.year, 12, 31)
            desc = f"Год: {d_from.year}"
            return start, end, desc

        # Произвольный период: используем date_from и date_to
        # если пользователь перепутал порядок — исправим
        start = d_from
        end = d_to
        if start > end:
            start, end = end, start
        desc = f"Произвольный период: {start.strftime('%Y-%m-%d')} — {end.strftime('%Y-%m-%d')}"
        return start, end, desc

    def generate_report(self):
        try:
            sales, purchases, services, payroll, stock = self.get_data()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))
            return

        try:
            # вычислим реальный период в зависимости от выбора (месяц/квартал/год/произвольный)
            start, end, desc = self._compute_period()
            self.period_info.setText(f"Используемый период: {desc} ({start.strftime('%Y-%m-%d')} — {end.strftime('%Y-%m-%d')})")

            def agg_monthly(df, date_col="date"):
                df = df.copy()
                df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
                mask = (df[date_col].dt.date >= start) & (df[date_col].dt.date <= end)
                df = df.loc[mask]
                if df.empty:
                    return pd.Series(dtype=float)
                s = df.groupby(df[date_col].dt.to_period("M"))["amount"].sum()
                s.index = s.index.to_timestamp()
                return s

            s_sales = agg_monthly(sales)
            s_pur = agg_monthly(purchases)
            s_serv = agg_monthly(services)
            s_pay = agg_monthly(payroll)

            idx = sorted(set(s_sales.index.tolist() + s_pur.index.tolist() + s_serv.index.tolist() + s_pay.index.tolist()))
            rows = []
            for ts in idx:
                rows.append({
                    "Месяц": ts.strftime("%Y-%m"),
                    "Продажи": float(s_sales.get(ts, 0.0)),
                    "Закупки": float(s_pur.get(ts, 0.0)),
                    "Услуги": float(s_serv.get(ts, 0.0)),
                    "ФОТ": float(s_pay.get(ts, 0.0))
                })
            df = pd.DataFrame(rows)
            if df.empty:
                QMessageBox.information(self, "Отчёт", "Нет данных за выбранный период")
                self.table.setRowCount(0)
                self.last_df = pd.DataFrame()
                return

            # итоговая строка
            totals = {
                "Месяц": "Итого",
                "Продажи": df["Продажи"].sum(),
                "Закупки": df["Закупки"].sum(),
                "Услуги": df["Услуги"].sum(),
                "ФОТ": df["ФОТ"].sum()
            }
            df = pd.concat([df, pd.DataFrame([totals])], ignore_index=True)
            self.last_df = df

            # защита от слишком большого вывода
            MAX_ROWS = 5000
            if len(df) > MAX_ROWS:
                QMessageBox.warning(self, "Внимание", f"Слишком много строк ({len(df)}). Отображается первые {MAX_ROWS} строк.")
                display_df = df.head(MAX_ROWS)
            else:
                display_df = df

            self.table.setColumnCount(len(display_df.columns))
            self.table.setHorizontalHeaderLabels(display_df.columns.tolist())
            self.table.setRowCount(len(display_df))
            for i, row in display_df.iterrows():
                for j, col in enumerate(display_df.columns):
                    item = QTableWidgetItem(str(row[col]))
                    if col != "Месяц":
                        item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                    self.table.setItem(int(i), j, item)
            self.table.resizeColumnsToContents()
            QMessageBox.information(self, "Отчёт", "Отчёт сформирован")
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Ошибка формирования отчёта", str(e))

    def export_report(self):
        """Экспорт последнего сформированного отчёта в Excel или CSV."""
        if self.last_df is None or self.last_df.empty:
            QMessageBox.information(self, "Экспорт", "Нет данных для экспорта")
            return

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить отчёт",
            "",
            "Excel (*.xlsx);;CSV (*.csv)"
        )
        if not path:
            return

        try:
            if path.endswith(".csv"):
                self.last_df.to_csv(path, index=False, encoding="utf-8-sig")
            else:
                # по умолчанию — Excel
                self.last_df.to_excel(path, index=False)
            QMessageBox.information(self, "Экспорт", f"Отчёт успешно сохранён:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка экспорта", str(e))