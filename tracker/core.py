import win32gui
import win32process
import psutil
import threading
import time
from tracker import database

# 常被误认为“使用”的系统进程，默认跳过
IGNORE_PROCESSES = {"explorer.exe", "searchhost.exe", "textinputhost.exe", "applicationframehost.exe", "systemsettings.exe"}

def get_foreground_process_name():
    try:
        hwnd = win32gui.GetForegroundWindow()
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        process = psutil.Process(pid)
        name = process.name().lower()
        # 过滤空闲/系统界面
        if name in IGNORE_PROCESSES or "idle" in name:
            return None
        return name
    except Exception:
        return None

class TrackerThread(threading.Thread):
    def __init__(self, interval=5):
        super().__init__(daemon=True)
        self.interval = interval
        self.running = True

    def run(self):
        database.init_db()
        while self.running:
            pname = get_foreground_process_name()
            if pname and not database.is_whitelisted(pname):
                database.add_usage(pname, seconds=self.interval)
            time.sleep(self.interval)

    def stop(self):
        self.running = False
