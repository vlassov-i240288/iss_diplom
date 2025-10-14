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
def create_sample_files():
    """
    Если есть openpyxl — создаём data.xlsx с листами.
    Иначе — создаём отдельные CSV-файлы: sales.csv, purchases.csv, services.csv, payroll.csv, stock.csv
    """
    sales_df = pd.DataFrame({
        "date": pd.date_range("2025-01-01", periods=12, freq="ME"),
        "product": np.random.choice(["A", "B", "C", "D", "E"], 12),
        "amount": (1000 + 2000 * np.random.rand(12)).round(0)
    })
    purchases_df = pd.DataFrame({
        "date": pd.date_range("2025-01-01", periods=12, freq="ME"),
        "product": np.random.choice(["A", "B", "C", "D", "E"], 12),
        "amount": (500 + 1500 * np.random.rand(12)).round(0)
    })
    services_df = pd.DataFrame({
        "date": pd.date_range("2025-01-01", periods=12, freq="ME"),
        "service": np.random.choice(["S1", "S2", "S3"], 12),
        "amount": (800 + 1200 * np.random.rand(12)).round(0)
    })
    payroll_df = pd.DataFrame({
        "date": pd.date_range("2025-01-01", periods=5, freq="ME"),
        "employee": ["Emp1", "Emp2", "Emp3", "Emp4", "Emp5"],
        "amount": (2000 + 1000 * np.random.rand(5)).round(0)
    })
    stock_df = pd.DataFrame({
        "product": ["product A", "product B", "product C", "product D", "product E"],
        "amount": (100 + 500 * np.random.rand(5)).round(0)
    })

    if OPENPYXL:
        try:
            with pd.ExcelWriter(EXCEL_FILE, engine="openpyxl") as writer:
                sales_df.to_excel(writer, sheet_name="sales", index=False)
                purchases_df.to_excel(writer, sheet_name="purchases", index=False)
                services_df.to_excel(writer, sheet_name="services", index=False)
                payroll_df.to_excel(writer, sheet_name="payroll", index=False)
                stock_df.to_excel(writer, sheet_name="stock", index=False)
            print(f"Создан {EXCEL_FILE}")
            return
        except Exception as e:
            print("Не удалось записать xlsx:", e)
    # fallback to CSVs
    sales_df.to_csv("sales.csv", index=False)
    purchases_df.to_csv("purchases.csv", index=False)
    services_df.to_csv("services.csv", index=False)
    payroll_df.to_csv("payroll.csv", index=False)
    stock_df.to_csv("stock.csv", index=False)
    print("Созданы CSV-файлы: sales.csv, purchases.csv, services.csv, payroll.csv, stock.csv")

# ----------------- Загрузка данных -----------------
def load_data_from_file(path=EXCEL_FILE):
    # если есть xlsx и openpyxl - читаем, иначе читаем csvs или создаём примеры
    if OPENPYXL and os.path.exists(path):
        try:
            sales = pd.read_excel(path, sheet_name="sales", parse_dates=["date"])
            purchases = pd.read_excel(path, sheet_name="purchases", parse_dates=["date"])
            services = pd.read_excel(path, sheet_name="services", parse_dates=["date"])
            payroll = pd.read_excel(path, sheet_name="payroll", parse_dates=["date"])
            stock = pd.read_excel(path, sheet_name="stock")
            return sales, purchases, services, payroll, stock
        except Exception as e:
            # если чтение xlsx провалилось — попробуем CSV
            print("Ошибка чтения xlsx, пробуем CSV:", e)
    # попытка чтения CSV
    csv_files = ["sales.csv", "purchases.csv", "services.csv", "payroll.csv", "stock.csv"]
    if all(os.path.exists(f) for f in csv_files):
        try:
            sales = pd.read_csv("sales.csv", parse_dates=["date"])
            purchases = pd.read_csv("purchases.csv", parse_dates=["date"])
            services = pd.read_csv("services.csv", parse_dates=["date"])
            payroll = pd.read_csv("payroll.csv", parse_dates=["date"])
            stock = pd.read_csv("stock.csv")
            return sales, purchases, services, payroll, stock
        except Exception as e:
            raise RuntimeError(f"Ошибка при чтении CSV: {e}")
    # если ничего нет — создаём пример
    create_sample_files()
    # рекурсивно попытаемся снова загрузить
    return load_data_from_file(path)