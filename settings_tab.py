from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFileDialog, QMessageBox
from PyQt5.QtGui import QFont
import shutil
import pandas as pd
from datetime import datetime
from config import USERS_DB, EXCEL_FILE
import traceback
import os

# ----------------- Вкладка Настроек -----------------
class SettingsTab(QWidget):
    def __init__(self, on_import_callback):
        """
        Вкладка «Настройки»:
        - Импорт данных из Excel/CSV
        - Резервное копирование базы данных
        """
        super().__init__()
        self.on_import = on_import_callback

        layout = QVBoxLayout(self)

        # Заголовок
        title = QLabel("Настройки")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        layout.addWidget(title)

        # Кнопки
        btn_layout = QHBoxLayout()
        self.btn_import = QPushButton("Импорт Excel/CSV (в таблицу data.xlsx)")
        self.btn_backup = QPushButton("Резервное копирование БД")
        btn_layout.addWidget(self.btn_import)
        btn_layout.addWidget(self.btn_backup)
        layout.addLayout(btn_layout)

        # Сигналы
        self.btn_import.clicked.connect(self.import_file)
        self.btn_backup.clicked.connect(self.backup_db)

    def import_file(self):
        """Импорт данных из Excel или CSV в локальные файлы проекта."""
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите файл для импорта",
            "",
            "Excel files (*.xlsx);;CSV files (*.csv)"
        )
        if not path:
            return

        try:
            if path.lower().endswith(".csv"):
                QMessageBox.information(
                    self, "Импорт CSV", "CSV будет сохранён как 'sales.csv'"
                )
                df = pd.read_csv(path)
                df.to_csv("sales.csv", index=False)
                QMessageBox.information(self, "Импорт", "CSV успешно импортирован в sales.csv")

            else:
                # Проверка на совпадение исходного и целевого пути
                if os.path.abspath(path) == os.path.abspath(EXCEL_FILE):
                    QMessageBox.information(
                        self,
                        "Импорт Excel",
                        "Вы выбрали тот же файл, который используется в проекте.\nКопирование не требуется."
                    )
                else:
                    shutil.copy(path, EXCEL_FILE)
                    QMessageBox.information(self, "Импорт", f"Файл импортирован как {EXCEL_FILE}")

            # После успешного импорта вызвать обновление данных в других вкладках
            if self.on_import:
                self.on_import()

        except Exception as e:
            traceback.print_exc()
            QMessageBox.critical(self, "Ошибка импорта", str(e))

    def backup_db(self):
        """Создание резервной копии файла базы данных."""
        try:
            if not os.path.exists(USERS_DB):
                QMessageBox.warning(self, "Ошибка", f"Файл базы данных не найден: {USERS_DB}")
                return

            now = datetime.now().strftime("%Y%m%d_%H%M%S")
            dest = f"{USERS_DB}.backup.{now}"
            shutil.copy(USERS_DB, dest)
            QMessageBox.information(self, "Бэкап", f"База данных скопирована в:\n{dest}")

        except Exception as e:
            traceback.print_exc()
            QMessageBox.critical(self, "Ошибка бэкапа", str(e))