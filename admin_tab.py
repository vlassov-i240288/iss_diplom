from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QHBoxLayout, QLabel, QMessageBox, QInputDialog
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from password_utils import hash_password
from config import USERS_DB
import sqlite3

# ----------------- Вкладка Администрирования -----------------
class AdminTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        title = QLabel("Управление пользователями")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        layout.addWidget(title)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["ID", "Логин", "Роль"])
        self.table.setSelectionBehavior(self.table.SelectRows)
        self.table.setEditTriggers(self.table.NoEditTriggers)
        self.table.setSortingEnabled(True)
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("Добавить")
        self.btn_edit = QPushButton("Изменить")
        self.btn_delete = QPushButton("Удалить")
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_delete)
        layout.addLayout(btn_layout)

        self.btn_add.clicked.connect(self.add_user)
        self.btn_edit.clicked.connect(self.edit_user)
        self.btn_delete.clicked.connect(self.delete_user)

        self.load_users()

    def load_users(self):
        try:
            conn = sqlite3.connect(USERS_DB)
            c = conn.cursor()
            c.execute("SELECT id, username, role FROM users ORDER BY id")
            rows = c.fetchall()
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось получить пользователей: {e}")
            rows = []
        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                item = QTableWidgetItem(str(val))
                if j == 0:
                    item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(i, j, item)
        self.table.resizeColumnsToContents()

    def add_user(self):
        username, ok = QInputDialog.getText(self, "Добавить пользователя", "Логин:")
        if not ok or not username.strip():
            return
        password, ok = QInputDialog.getText(self, "Добавить пользователя", "Пароль:", QLineEdit.Password)
        if not ok or not password:
            return
        role, ok = QInputDialog.getItem(self, "Добавить пользователя", "Роль:", ["admin", "user"], 1, False)
        if not ok:
            return
        try:
            conn = sqlite3.connect(USERS_DB)
            c = conn.cursor()
            c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                      (username.strip(), hash_password(password), role))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Успех", f"Пользователь '{username}' добавлен")
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Ошибка", "Пользователь с таким логином уже существует")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось добавить пользователя: {e}")
        self.load_users()

    def edit_user(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите пользователя")
            return
        user_id = int(self.table.item(row, 0).text())
        try:
            conn = sqlite3.connect(USERS_DB)
            c = conn.cursor()
            c.execute("SELECT username, role FROM users WHERE id=?", (user_id,))
            record = c.fetchone()
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка БД: {e}")
            return
        if not record:
            QMessageBox.warning(self, "Ошибка", "Пользователь не найден")
            self.load_users()
            return
        new_username, ok = QInputDialog.getText(self, "Изменить пользователя", "Логин:", text=record[0])
        if not ok or not new_username.strip():
            return
        new_password, ok = QInputDialog.getText(self, "Изменить пользователя", "Пароль (оставьте пустым, если не менять):", QLineEdit.Password)
        if not ok:
            return
        new_role, ok = QInputDialog.getItem(self, "Изменить пользователя", "Роль:", ["admin", "user"], 0, False)
        if not ok:
            return
        try:
            conn = sqlite3.connect(USERS_DB)
            c = conn.cursor()
            if new_password:
                c.execute("UPDATE users SET username=?, password=?, role=? WHERE id=?",
                          (new_username.strip(), hash_password(new_password), new_role, user_id))
            else:
                c.execute("UPDATE users SET username=?, role=? WHERE id=?", (new_username.strip(), new_role, user_id))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Успех", "Данные пользователя обновлены")
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Ошибка", "Новый логин уже занят")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось обновить данные: {e}")
        self.load_users()

    def delete_user(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите пользователя для удаления")
            return
        user_id = int(self.table.item(row, 0).text())
        username = self.table.item(row, 1).text()
        if username == "admin":
            QMessageBox.warning(self, "Ошибка", "Нельзя удалить администратора 'admin'")
            return
        confirm = QMessageBox.question(self, "Подтверждение", f"Удалить пользователя '{username}'?", QMessageBox.Yes | QMessageBox.No)
        if confirm != QMessageBox.Yes:
            return
        try:
            conn = sqlite3.connect(USERS_DB)
            c = conn.cursor()
            c.execute("DELETE FROM users WHERE id=?", (user_id,))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Успех", "Пользователь удалён")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось удалить пользователя: {e}")
        self.load_users()