import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QGridLayout, QTabWidget,
    QLabel, QMessageBox, QScrollArea, QPushButton, QAction, QToolBar, QStatusBar
)
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtCore import Qt
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import traceback
from data_utils import load_data_from_file
from reports_tab import ReportsTab
from analytics_tab import AnalyticsTab
from kpi_tab import KpiTab
from settings_tab import SettingsTab
from admin_tab import AdminTab
from recommendations_tab import RecommendationsTab  # Новый импорт

# ----------------- Главное приложение -----------------
class DashboardApp(QMainWindow):
    def __init__(self, role, username):
        super().__init__()
        self.setWindowTitle("Компания — Дашборд")
        self.resize(1200, 820)
        self.role = role
        self.username = username
        self.setFont(QFont("Segoe UI", 10))

        # Menu & Toolbar
        self._create_menu()
        self._create_toolbar()
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        # Tabs
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        # вкладка "Дашборд"
        self.dashboard_tab = QWidget()
        self.dashboard_layout = QVBoxLayout(self.dashboard_tab)

        # кнопка "Обновить данные"
        self.btn_refresh = QPushButton("🔄 Обновить данные")
        self.btn_refresh.setFont(QFont("Segoe UI", 11))
        self.btn_refresh.clicked.connect(self.refresh_dashboard)
        self.dashboard_layout.addWidget(self.btn_refresh)

        # скролл для графиков
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.dashboard_layout.addWidget(self.scroll)

        self.tabs.addTab(self.dashboard_tab, "📊 Дашборд")

        # Отчёты
        self.reports_tab = ReportsTab(self.safe_get_data)
        self.tabs.addTab(self.reports_tab, "📁 Отчёты")

        # Аналитика
        self.analytics_tab = AnalyticsTab(self.safe_get_data)
        self.tabs.addTab(self.analytics_tab, "🔎 Аналитика")

        # KPI
        self.kpi_tab = KpiTab(self.safe_get_data)
        self.tabs.addTab(self.kpi_tab, "📈 KPI")

        # Рекомендации по закупкам
        self.recommendations_tab = RecommendationsTab(self.safe_get_data)
        self.tabs.addTab(self.recommendations_tab, "🛒 Рекомендации")

        # Настройки и админка
        self.settings_tab = SettingsTab(self.on_import)
        self.tabs.addTab(self.settings_tab, "⚙ Настройки")
        if self.role == "admin":
            self.tabs.addTab(AdminTab(), "🛠 Администрирование")

        # строка состояния
        self.update_status("Готово")

        # первый запуск
        self.refresh_dashboard()

    def _create_menu(self):
        menubar = self.menuBar()
        file_menu = menubar.addMenu("&Файл")
        exit_action = QAction("Выход", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        view_menu = menubar.addMenu("&Вид")
        refresh_action = QAction("Обновить", self)
        refresh_action.triggered.connect(self.refresh_dashboard)
        view_menu.addAction(refresh_action)

        help_menu = menubar.addMenu("&Справка")
        about_action = QAction("О программе", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def _create_toolbar(self):
        toolbar = QToolBar("Main")
        self.addToolBar(toolbar)
        toolbar.setMovable(False)
        refresh_action = QAction(QIcon(), "Обновить", self)
        refresh_action.triggered.connect(self.refresh_dashboard)
        toolbar.addAction(refresh_action)

    def update_status(self, text):
        status = f"Пользователь: {self.username} | Роль: {self.role} | {text}"
        self.statusBar().showMessage(status)

    def show_about(self):
        QMessageBox.information(self, "О программе", "Дашборд — пример интерфейса для компании.\n(c) Пример 2025")

    def safe_get_data(self):
        try:
            data = load_data_from_file()
            self.update_status("Данные загружены успешно")
            return data
        except Exception as e:
            self.update_status("Ошибка при загрузке данных")
            raise

    def on_import(self):
        self.refresh_dashboard()
        self.update_status("Импорт данных завершён")

    def refresh_dashboard(self):
        try:
            self.sales, self.purchases, self.services, self.payroll, self.stock = load_data_from_file()
        except Exception as e:
            traceback.print_exc()
            QMessageBox.critical(self, "Ошибка", str(e))
            self.update_status("Ошибка при загрузке данных")
            return

        try:
            container = QWidget()
            grid = QGridLayout(container)
            grid.setContentsMargins(12, 12, 12, 12)
            grid.setHorizontalSpacing(18)
            grid.setVerticalSpacing(18)

            r, c = 0, 0

            # --- Продажи по месяцам ---
            fig1 = plt.Figure(figsize=(5, 6))
            ax1 = fig1.add_subplot(111)
            sales_by_month = self.sales.copy()
            sales_by_month["date"] = pd.to_datetime(sales_by_month["date"], errors="coerce")
            sales_monthly = sales_by_month.groupby(sales_by_month["date"].dt.to_period("M"))["amount"].sum()
            if not sales_monthly.empty:
                sales_monthly.index = sales_monthly.index.to_timestamp()
                ax1.bar(sales_monthly.index.astype(str), sales_monthly.values)
            ax1.set_title("Продажи по месяцам")
            ax1.tick_params(axis='x', rotation=15)
            grid.addWidget(FigureCanvas(fig1), r, c); c += 1

            # --- Топ-5 товаров ---
            fig2 = plt.Figure(figsize=(5, 6))
            ax2 = fig2.add_subplot(111)
            if "product" in self.sales.columns:
                top_products = self.sales.groupby("product")["amount"].sum().nlargest(5)
                ax2.bar(top_products.index.astype(str), top_products.values)
            ax2.set_title("Топ-5 товаров")
            ax2.tick_params(axis='x', rotation=15)
            grid.addWidget(FigureCanvas(fig2), r, c); r += 1; c = 0

            # --- Закупки vs Продажи ---
            fig3 = plt.Figure(figsize=(5, 6))
            ax3 = fig3.add_subplot(111)
            totals = pd.DataFrame({
                "Итого": [self.sales["amount"].sum(), self.purchases["amount"].sum()]
            }, index=["Продажи", "Закупки"])
            ax3.bar(totals.index.astype(str), totals["Итого"].values)
            ax3.set_title("Закупки vs Продажи (итого)")
            grid.addWidget(FigureCanvas(fig3), r, c); c += 1

            # --- Услуги по месяцам ---
            fig4 = plt.Figure(figsize=(5, 6))
            ax4 = fig4.add_subplot(111)
            services_df = self.services.copy()
            services_df["date"] = pd.to_datetime(services_df["date"], errors="coerce")
            if not services_df.empty:
                services_monthly = services_df.groupby(services_df["date"].dt.to_period("M"))["amount"].sum()
                services_monthly.index = services_monthly.index.to_timestamp()
                ax4.plot(services_monthly.index.astype(str), services_monthly.values, marker="o")
            ax4.set_title("Услуги по месяцам")
            ax4.tick_params(axis='x', rotation=15)
            grid.addWidget(FigureCanvas(fig4), r, c); r += 1; c = 0

            # --- ФОТ (pie) ---
            fig5 = plt.Figure(figsize=(5, 6))
            ax5 = fig5.add_subplot(111)
            if not self.payroll.empty and "employee" in self.payroll.columns:
                payroll_sum = self.payroll.groupby("employee")["amount"].sum()
                ax5.pie(payroll_sum.values, labels=payroll_sum.index, autopct="%1.1f%%")
            ax5.set_ylabel("")
            ax5.set_title("ФОТ — доля сотрудников")
            grid.addWidget(FigureCanvas(fig5), r, c); c += 1

            # --- Остатки на складе ---
            fig6 = plt.Figure(figsize=(5, 6))
            ax6 = fig6.add_subplot(111)
            if "product" in self.stock.columns:
                ax6.bar(self.stock["product"].astype(str), self.stock["amount"].values)
                ax6.tick_params(axis='x', rotation=15)
            ax6.set_title("Остатки на складе")
            grid.addWidget(FigureCanvas(fig6), r, c); r += 1; c = 0

            # --- KPI ---
            total_sales = float(self.sales["amount"].sum()) if not self.sales.empty else 0.0
            total_services = float(self.services["amount"].sum()) if not self.services.empty else 0.0
            total_purchases = float(self.purchases["amount"].sum()) if not self.purchases.empty else 0.0
            total_payroll = float(self.payroll["amount"].sum()) if not self.payroll.empty else 0.0
            denom = (total_purchases + total_payroll)
            kpi = (total_sales + total_services) / denom if denom != 0 else float("inf")
            kpi_label = QLabel(f"KPI эффективности: {kpi:.2f}" if np.isfinite(kpi) else "KPI: ∞")
            kpi_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
            kpi_label.setAlignment(Qt.AlignCenter)
            grid.addWidget(kpi_label, r, 0, 1, 2)

            self.scroll.setWidget(container)
            self.update_status("Дашборд обновлён")
        except Exception as e:
            traceback.print_exc()
            QMessageBox.critical(self, "Ошибка обновления дашборда", str(e))