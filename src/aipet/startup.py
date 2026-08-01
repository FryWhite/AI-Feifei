from __future__ import annotations

import sys
import winreg


class StartupManager:
    KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
    NAME = "AI-Feifei"

    def _command(self) -> str:
        if getattr(sys, "frozen", False):
            return f'"{sys.executable}"'
        return f'"{sys.executable}" "{sys.argv[0]}"'

    def is_enabled(self) -> bool:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, self.KEY) as key:
                value, _ = winreg.QueryValueEx(key, self.NAME)
                return value == self._command()
        except OSError:
            return False

    def set_enabled(self, enabled: bool) -> None:
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, self.KEY) as key:
            if enabled:
                winreg.SetValueEx(key, self.NAME, 0, winreg.REG_SZ, self._command())
            else:
                try:
                    winreg.DeleteValue(key, self.NAME)
                except FileNotFoundError:
                    pass

