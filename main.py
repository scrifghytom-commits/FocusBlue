import sys
from PyQt5.QtWidgets import QApplication
from ui.main_window import MainWindow
from tracker import database

if __name__ == "__main__":
    database.init_db()
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
