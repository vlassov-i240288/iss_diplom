import sys
from PyQt5.QtWidgets import QApplication, QMessageBox, QDialog
import traceback
from db_init import init_users_db
from login_dialog import LoginDialog
from dashboard_app import DashboardApp

# ----------------- Запуск приложения -----------------
def main():
    app = QApplication(sys.argv)

    # глобальный перехват необработанных исключений (покажем сообщение и трассировку)
    def handle_exception(exc_type, exc_value, exc_tb):
        traceback.print_exception(exc_type, exc_value, exc_tb)
        try:
            QMessageBox.critical(None, "Необработанная ошибка", f"{exc_value}")
        except Exception:
            pass
        # затем стандартный хук
        sys.__excepthook__(exc_type, exc_value, exc_tb)
    sys.excepthook = handle_exception

    init_users_db()
    login = LoginDialog()
    if login.exec_() == QDialog.Accepted:
        role = login.role
        username = login.username
        window = DashboardApp(role, username)
        window.show()
        sys.exit(app.exec_())
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()