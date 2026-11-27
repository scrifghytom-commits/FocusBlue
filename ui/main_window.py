import os
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QTableWidget, QTableWidgetItem, QPushButton,
                             QTabWidget, QHeaderView, QMessageBox)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QFont
from tracker.core import TrackerThread
from tracker import database

# 获取当前文件所在目录下的 styles.qss
QSS_PATH = os.path.join(os.path.dirname(__file__), "styles.qss")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FocusBlue · 软件使用时长统计")
        self.resize(720, 520)
        
        # 正确的位置：在 __init__ 内部使用 self.setStyleSheet
        self.setStyleSheet(open(QSS_PATH, encoding="utf-8").read())
        
        self.tracker = TrackerThread(interval=5)
        self.tracker.start()
        self.init_ui()
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_table)
        self.refresh_timer.start(3000)

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # 顶部标题
        title = QLabel("今日软件使用时长")
        title.setFont(QFont("Microsoft YaHei", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # 标签页
        tabs = QTabWidget()
        # 概览页
        overview = QWidget()
        ov_layout = QVBoxLayout(overview)
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["软件/进程", "时长", "占比"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        ov_layout.addWidget(self.table)
        tabs.addTab(overview, "今日概览")

        # 白名单页（简易占位，可扩展）
        whitelist_page = QWidget()
        wl_layout = QVBoxLayout(whitelist_page)
        wl_layout.addWidget(QLabel("白名单功能：在代码中调用 database 添加进程名即可跳过统计。\n当前版本已默认过滤系统空闲进程。"))
        tabs.addTab(whitelist_page, "设置")

        layout.addWidget(tabs)
        self.refresh_table()

    def refresh_table(self):
        rows = database.get_today_stats()
        total = sum(r[1] for r in rows) if rows else 1
        self.table.setRowCount(len(rows))
        for i, (pname, secs) in enumerate(rows):
            # 格式化时长
            m, s = divmod(secs, 60)
            h, m = divmod(m, 60)
            if h > 0:
                time_str = f"{h}小时{m}分"
            else:
                time_str = f"{m}分{s}秒"
            self.table.setItem(i, 0, QTableWidgetItem(pname))
            self.table.setItem(i, 1, QTableWidgetItem(time_str))
            percent = f"{(secs/total)*100:.1f}%"
            self.table.setItem(i, 2, QTableWidgetItem(percent))

    def closeEvent(self, event):
        self.tracker.stop()
        event.accept()
