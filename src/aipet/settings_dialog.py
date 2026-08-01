from dataclasses import replace

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox, QDialog, QFormLayout, QHBoxLayout, QLineEdit, QPushButton, QVBoxLayout
)


class SettingsDialog(QDialog):
    settings_saved = Signal(object)

    def __init__(self, settings, parent=None):
        super().__init__(parent)
        self._settings = settings
        self.setWindowTitle("菲菲设置")
        self.key = QLineEdit(settings.api_key)
        self.key.setEchoMode(QLineEdit.Password)
        self.url = QLineEdit(settings.api_base_url)
        self.model = QLineEdit(settings.api_model)
        self.size = QComboBox()
        self.size.addItems(["160", "240", "320"])
        self.size.setCurrentText(str(settings.pet_height))
        form = QFormLayout()
        form.addRow("API Key", self.key)
        form.addRow("接口地址", self.url)
        form.addRow("模型", self.model)
        form.addRow("宠物高度", self.size)
        save = QPushButton("保存")
        cancel = QPushButton("取消")
        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addLayout(buttons)
        save.clicked.connect(self._save)
        cancel.clicked.connect(self.reject)

    def _save(self):
        settings = replace(
            self._settings,
            api_key=self.key.text().strip(),
            api_base_url=self.url.text().strip() or "https://api.deepseek.com",
            api_model=self.model.text().strip() or "deepseek-v4-flash",
            pet_height=int(self.size.currentText()),
        )
        self.settings_saved.emit(settings)
        self.accept()

