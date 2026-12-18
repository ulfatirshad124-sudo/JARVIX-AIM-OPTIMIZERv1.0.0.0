import sys, os, json, winreg, ctypes, subprocess
from datetime import datetime
from pathlib import Path
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QStackedWidget, QLineEdit, QMessageBox,
    QProgressBar, QTextEdit, QFrame
)

APP_NAME = "JARVIX AIM OPTIMIZER"
CHANNEL = "https://www.youtube.com/@Jarvix_officials"
PASSWORD = "9233"
BACKUP_DIR = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "JarvixAimOptimizer" / "backups"

# Only documented, reversible Windows settings are included.
# Unknown/BlueStacks-internal/AimBot-labelled values from third-party .reg files
# are deliberately NOT imported.
REG_SETTINGS = [
    (winreg.HKEY_CURRENT_USER, r"System\GameConfigStore", "GameDVR_Enabled", 0, winreg.REG_DWORD),
    (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\GameDVR", "AppCaptureEnabled", 0, winreg.REG_DWORD),
]

MOUSE_SETTINGS = [
    (winreg.HKEY_CURRENT_USER, r"Control Panel\Mouse", "MouseSpeed", "0", winreg.REG_SZ),
    (winreg.HKEY_CURRENT_USER, r"Control Panel\Mouse", "MouseThreshold1", "0", winreg.REG_SZ),
    (winreg.HKEY_CURRENT_USER, r"Control Panel\Mouse", "MouseThreshold2", "0", winreg.REG_SZ),
]

def read_value(root, key_path, name):
    try:
        with winreg.OpenKey(root, key_path, 0, winreg.KEY_READ) as key:
            value, kind = winreg.QueryValueEx(key, name)
            return {"exists": True, "value": value, "kind": kind}
    except FileNotFoundError:
        return {"exists": False}

def write_value(root, key_path, name, value, kind):
    with winreg.CreateKeyEx(root, key_path, 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, name, 0, kind, value)

def optimize():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_file = BACKUP_DIR / f"backup-{stamp}.json"
    changes = REG_SETTINGS + MOUSE_SETTINGS
    backup = []
    for root, path, name, value, kind in changes:
        old = read_value(root, path, name)
        backup.append({
            "root": "HKCU", "path": path, "name": name,
            "old": old, "new": value, "kind": kind
        })
    backup_file.write_text(json.dumps(backup, indent=2), encoding="utf-8")

    applied, errors = [], []
    for root, path, name, value, kind in changes:
        try:
            write_value(root, path, name, value, kind)
            applied.append(f"{path}\\{name}")
        except OSError as exc:
            errors.append(f"{path}\\{name}: {exc}")
    return backup_file, applied, errors

def restore_latest():
    if not BACKUP_DIR.exists():
        raise FileNotFoundError("No backup folder found.")
    backups = sorted(BACKUP_DIR.glob("backup-*.json"), reverse=True)
    if not backups:
        raise FileNotFoundError("No backup file found.")
    data = json.loads(backups[0].read_text(encoding="utf-8"))
    restored, errors = [], []
    for item in data:
        try:
            path, name, old = item["path"], item["name"], item["old"]
            if old["exists"]:
                write_value(winreg.HKEY_CURRENT_USER, path, name, old["value"], old["kind"])
            else:
                try:
                    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_SET_VALUE) as key:
                        winreg.DeleteValue(key, name)
                except FileNotFoundError:
                    pass
            restored.append(f"{path}\\{name}")
        except OSError as exc:
            errors.append(f"{item['path']}\\{item['name']}: {exc}")
    return backups[0], restored, errors

class Jarvix(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setFixedSize(820, 820)
        self.setStyleSheet("""
            QWidget { background:#090909; color:#f2f2f2; font-family:Segoe UI; }
            QLabel#brand { color:#ff3038; font-size:29px; font-weight:900; }
            QLabel#sub { color:#999; font-size:11px; letter-spacing:2px; }
            QFrame#panel { background:#151515; border:1px solid #3a171a; border-radius:14px; }
            QPushButton { background:#b5121b; color:white; border:0; border-radius:9px;
                          padding:13px 18px; font-weight:800; }
            QPushButton:hover { background:#ef2632; }
            QPushButton:disabled { background:#444; color:#aaa; }
            QLineEdit, QTextEdit { background:#101010; border:1px solid #622027;
                                   border-radius:8px; padding:10px; color:white; }
            QProgressBar { border:1px solid #622027; border-radius:7px; text-align:center; }
            QProgressBar::chunk { background:#e3222d; border-radius:6px; }
        """)
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.make_loading()
        self.make_password()
        self.make_dashboard()
        self.stack.setCurrentIndex(0)
        self.progress_value = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.load_step)
        self.timer.start(25)

    def make_loading(self):
        page = QWidget(); layout = QVBoxLayout(page); layout.setAlignment(Qt.AlignCenter)
        title = QLabel("JARVIX"); title.setObjectName("brand"); title.setAlignment(Qt.AlignCenter)
        sub = QLabel("AIM OPTIMIZER  •  ESPORTS EDITION"); sub.setObjectName("sub"); sub.setAlignment(Qt.AlignCenter)
        self.loading_bar = QProgressBar(); self.loading_bar.setFixedWidth(420); self.loading_bar.setRange(0,100)
        layout.addWidget(title); layout.addWidget(sub); layout.addSpacing(25); layout.addWidget(self.loading_bar)
        self.stack.addWidget(page)

    def load_step(self):
        self.progress_value += 2
        self.loading_bar.setValue(self.progress_value)
        if self.progress_value >= 100:
            self.timer.stop()
            try:
                os.startfile(CHANNEL)
            except Exception:
                pass
            self.stack.setCurrentIndex(1)

    def make_password(self):
        page = QWidget(); layout = QVBoxLayout(page); layout.setAlignment(Qt.AlignCenter)
        title = QLabel("JARVIX"); title.setObjectName("brand"); title.setAlignment(Qt.AlignCenter)
        label = QLabel("ENTER ACCESS PASSWORD"); label.setAlignment(Qt.AlignCenter)
        self.password = QLineEdit(); self.password.setEchoMode(QLineEdit.Password)
        self.password.setPlaceholderText("Password")
        btn = QPushButton("UNLOCK")
        btn.clicked.connect(self.unlock)
        self.password.returnPressed.connect(self.unlock)
        layout.addWidget(title); layout.addWidget(label); layout.addWidget(self.password); layout.addWidget(btn)
        self.stack.addWidget(page)

    def unlock(self):
        if self.password.text() == PASSWORD:
            self.stack.setCurrentIndex(2)
        else:
            QMessageBox.warning(self, "Access denied", "Incorrect password.")

    def make_dashboard(self):
        page = QWidget(); layout = QVBoxLayout(page); layout.setContentsMargins(34,30,34,30); layout.setSpacing(16)
        title = QLabel("JARVIX AIM OPTIMIZER"); title.setObjectName("brand")
        sub = QLabel("BLACK × RED  |  WINDOWS + BLUESTACKS SETTINGS ASSISTANT"); sub.setObjectName("sub")
        panel = QFrame(); panel.setObjectName("panel"); pl = QVBoxLayout(panel)
        heading = QLabel("ONE-CLICK OPTIMIZATION"); heading.setStyleSheet("font-size:20px;font-weight:900;color:#ff454d;")
        desc = QLabel("Creates a backup, then applies a small set of reversible Windows settings.")
        desc.setWordWrap(True)
        self.optimize_btn = QPushButton("OPTIMIZE MY AIM")
        self.optimize_btn.setMinimumHeight(58); self.optimize_btn.clicked.connect(self.run_optimize)
        self.restore_btn = QPushButton("RESTORE LATEST BACKUP"); self.restore_btn.clicked.connect(self.run_restore)
        self.status = QTextEdit(); self.status.setReadOnly(True); self.status.setMinimumHeight(260)
        pl.addWidget(heading); pl.addWidget(desc); pl.addSpacing(8); pl.addWidget(self.optimize_btn)
        pl.addWidget(self.restore_btn); pl.addWidget(self.status)
        footer = QLabel("No aimbot • No game injection • No guaranteed headshots")
        footer.setObjectName("sub")
        layout.addWidget(title); layout.addWidget(sub); layout.addStretch(); layout.addWidget(panel); layout.addStretch(); layout.addWidget(footer)
        self.stack.addWidget(page)

    def run_optimize(self):
        self.optimize_btn.setEnabled(False)
        QApplication.processEvents()
        try:
            backup, applied, errors = optimize()
            self.status.setPlainText(
                f"OPTIMIZATION FINISHED\n\nBackup:\n{backup}\n\nApplied ({len(applied)}):\n"
                + "\n".join(applied) + "\n\nErrors:\n" + ("\n".join(errors) if errors else "None")
                + "\n\nSign out/restart Windows if a setting does not take effect."
            )
            QMessageBox.information(self, "JARVIX", "Optimization finished. Backup created.")
        except Exception as exc:
            QMessageBox.critical(self, "Optimization error", str(exc))
        finally:
            self.optimize_btn.setEnabled(True)

    def run_restore(self):
        try:
            backup, restored, errors = restore_latest()
            self.status.setPlainText(
                f"RESTORE FINISHED\nBackup used: {backup}\n\nRestored:\n"
                + "\n".join(restored) + "\n\nErrors:\n" + ("\n".join(errors) if errors else "None")
            )
            QMessageBox.information(self, "JARVIX", "Restore operation finished.")
        except Exception as exc:
            QMessageBox.warning(self, "Restore unavailable", str(exc))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Jarvix()
    window.show()
    sys.exit(app.exec())
