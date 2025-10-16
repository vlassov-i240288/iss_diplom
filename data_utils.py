import pandas as pd
import numpy as np
import os
from config import EXCEL_FILE

# проверим наличие openpyxl
try:
    import openpyxl
    OPENPYXL = True
except Exception:
    OPENPYXL = False

# ----------------- Сэмпл Excel / CSV -----------------
# def create_sample_files():
#     """
#     Если есть openpyxl — создаём data.xlsx с листами.
#     Иначе — создаём отдельные CSV-файлы: sales.csv, purchases.csv, services.csv, payroll.csv, stock.csv
#     """
#     # Адаптируем под новую структуру
#     # Продажи (sales)
#     sales_df = pd.DataFrame({
#         "Дата": pd.date_range("2025-01-01", periods=12, freq="ME"),
#         "Товар": np.random.choice(["A", "B", "C", "D", "E"], 12),
#         "Количество": np.random.randint(1, 50, 12),
#         "Цена": (1000 + 2000 * np.random.rand(12)).round(0),
#         "Клиент": np.random.choice(["ИП Иванов", "ООО 'ДомСтрой'"], 12)
#     })
#     sales_df["Сумма"] = sales_df["Количество"] * sales_df["Цена"]
#
#     # Закупки (purchases)
#     purchases_df = pd.DataFrame({
#         "Дата": pd.date_range("2025-01-01", periods=12, freq="ME"),
#         "Поставщик": np.random.choice(["ООО 'МегаСтройСнаб'", "ООО 'БазаСтрой'"], 12),
#         "Товар": np.random.choice(["A", "B", "C", "D", "E"], 12),
#         "Количество": np.random.randint(1, 50, 12),
#         "Цена закупки": (500 + 1500 * np.random.rand(12)).round(0)
#     })
#     purchases_df["Сумма"] = purchases_df["Количество"] * purchases_df["Цена закупки"]
#
#     # Услуги (services)
#     services_df = pd.DataFrame({
#         "Дата": pd.date_range("2025-01-01", periods=12, freq="ME"),
#         "Услуга": np.random.choice(["Консультация", "Доставка"], 12),
#         "Количество": np.random.randint(1, 20, 12),
#         "Стоимость": (800 + 1200 * np.random.rand(12)).round(0)
#     })
#
#     # Сотрудники (payroll)
#     payroll_df = pd.DataFrame({
#         "Сотрудник": ["Emp1", "Emp2", "Emp3", "Emp4", "Emp5"],
#         "Должность": np.random.choice(["Менеджер", "Бухгалтер"], 5),
#         "Начисления (₽)": (2000 + 1000 * np.random.rand(5)).round(0),
#         "Месяц": pd.date_range("2025-01-01", periods=5, freq="ME").strftime("%Y-%m")
#     })
#
#     # Остатки (stock)
#     stock_df = pd.DataFrame({
#         "Товар": ["product A", "product B", "product C", "product D", "product E"],
#         "Количество на складе": np.random.randint(10, 200, 5)
#     })
#
#     if OPENPYXL:
#         try:
#             with pd.ExcelWriter(EXCEL_FILE, engine="openpyxl") as writer:
#                 sales_df.to_excel(writer, sheet_name="Продажи", index=False)
#                 purchases_df.to_excel(writer, sheet_name="Закупки", index=False)
#                 services_df.to_excel(writer, sheet_name="Услуги", index=False)
#                 payroll_df.to_excel(writer, sheet_name="Сотрудники", index=False)
#                 stock_df.to_excel(writer, sheet_name="Остатки", index=False)
#             print(f"Создан {EXCEL_FILE}")
#             return
#         except Exception as e:
#             print("Не удалось записать xlsx:", e)
#     # fallback to CSVs
#     sales_df.to_csv("sales.csv", index=False)
#     purchases_df.to_csv("purchases.csv", index=False)
#     services_df.to_csv("services.csv", index=False)
#     payroll_df.to_csv("payroll.csv", index=False)
#     stock_df.to_csv("stock.csv", index=False)
#     print("Созданы CSV-файлы: sales.csv, purchases.csv, services.csv, payroll.csv, stock.csv")

# ----------------- Загрузка данных -----------------
import pandas as pd
import os

import pandas as pd
import os

import pandas as pd
import os

def load_data_from_file(path="data.xlsx"):
    # Проверяем наличие openpyxl
    try:
        import openpyxl
    except ImportError:
        raise ImportError("Модуль openpyxl не установлен. Установите его с помощью 'pip install openpyxl'.")

    # Проверяем существование файла
    if not os.path.exists(path):
        raise FileNotFoundError(f"Файл '{path}' не найден. Убедитесь, что файл data.xlsx находится в правильной директории.")

    try:
        # Чтение листов из Excel
        sales = pd.read_excel(path, sheet_name="Продажи", parse_dates=["Дата"])
        sales = sales.rename(columns={"Дата": "date", "Товар": "product", "Количество": "quantity", "Цена": "price", "Сумма": "amount", "Клиент": "client"})

        purchases = pd.read_excel(path, sheet_name="Закупки", parse_dates=["Дата"])
        purchases = purchases.rename(columns={"Дата": "date", "Поставщик": "supplier", "Товар": "product", "Количество": "quantity", "Цена закупки": "purchase_price", "Сумма": "amount"})

        services = pd.read_excel(path, sheet_name="Услуги", parse_dates=["Дата"])
        print("Доступные столбцы в services:", services.columns.tolist())  # Отладочный вывод
        services = services.rename(columns={"Дата": "date", "Услуга": "service", "Количество": "quantity", "Стоимость": "cost"})
        if "quantity" in services.columns and "cost" in services.columns:
            services["amount"] = services["quantity"] * services["cost"]
        else:
            raise ValueError("Столбцы 'Количество' или 'Стоимость' отсутствуют в листе 'Услуги'.")

        payroll = pd.read_excel(path, sheet_name="Сотрудники")
        payroll = payroll.rename(columns={"Сотрудник": "employee", "Должность": "position", "Начисления (₽)": "amount", "Месяц": "date"})
        if pd.api.types.is_numeric_dtype(payroll["date"]):
            payroll["date"] = pd.to_datetime(payroll["date"], origin='1899-12-30', unit='D')
        else:
            payroll["date"] = pd.to_datetime(payroll["date"])

        stock = pd.read_excel(path, sheet_name="Остатки")
        stock = stock.rename(columns={"Товар": "product", "Количество на складе": "amount"})

        return sales, purchases, services, payroll, stock
    except Exception as e:
        raise RuntimeError(f"Ошибка при чтении файла {path}: {e}")