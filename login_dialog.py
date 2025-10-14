from PyQt5.QtWidgets import QDialog, QFormLayout, QLineEdit, QDialogButtonBox, QMessageBox
from password_utils import verify_password
from config import USERS_DB
import sqlite3

# ----------------- Диалог логина -----------------
class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Авторизация")
        self.resize(360, 160)

        layout = QFormLayout(self)
        self.username_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)

        layout.addRow("Логин:", self.username_input)
        layout.addRow("Пароль:", self.password_input)

        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.try_login)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)

        self.role = None
        self.username = None

    def try_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        if not username or not password:
            QMessageBox.warning(self, "Ошибка", "Введите логин и пароль")
            return
        try:
            conn = sqlite3.connect(USERS_DB)
            c = conn.cursor()
            c.execute("SELECT password, role FROM users WHERE username=?", (username,))
            row = c.fetchone()
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось открыть базу: {e}")
            return

        if row and verify_password(row[0], password):
            self.role = row[1]
            self.username = username
            self.accept()
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")