from __future__ import annotations

import ctypes
import sys
from dataclasses import replace
from threading import Event

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal, Slot
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import QApplication, QMenu, QMessageBox, QSystemTrayIcon

from .chat_card import ChatCard
from .conversation import Conversation
from .deepseek import ChatError, DeepSeekClient, ERROR_MESSAGES
from .paths import resource_path
from .pet_window import PetWindow
from .settings import SettingsStore
from .settings_dialog import SettingsDialog
from .startup import StartupManager


class WorkerSignals(QObject):
    chunk = Signal(int, str, str)
    succeeded = Signal(int, str)
    failed = Signal(int, str)
    cancelled = Signal(int)


class ChatJob(QRunnable):
    def __init__(self, request_id, client, messages):
        super().__init__()
        self.request_id = request_id
        self.client = client
        self.messages = messages
        self.cancelled = Event()
        self.signals = WorkerSignals()

    def cancel(self):
        self.cancelled.set()

    @Slot()
    def run(self):
        answer_parts = []
        try:
            for kind, text in self.client.chat_stream(
                self.messages, self.cancelled
            ):
                if self.cancelled.is_set():
                    break
                if kind == "content":
                    answer_parts.append(text)
                self.signals.chunk.emit(self.request_id, kind, text)
            if self.cancelled.is_set():
                self.signals.cancelled.emit(self.request_id)
            elif answer_parts:
                self.signals.succeeded.emit(
                    self.request_id, "".join(answer_parts).strip()
                )
            else:
                self.signals.failed.emit(
                    self.request_id, ERROR_MESSAGES["unknown"]
                )
        except ChatError as exc:
            if self.cancelled.is_set():
                self.signals.cancelled.emit(self.request_id)
            else:
                self.signals.failed.emit(self.request_id, str(exc))


class AIPetApplication:
    def __init__(self):
        if sys.platform == "win32":
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "AI.Feifei.DesktopPet"
            )
        self.qt = QApplication.instance() or QApplication(sys.argv)
        self.qt.setQuitOnLastWindowClosed(False)
        self.icon = QIcon(str(resource_path("assets/app_icon.ico")))
        self.qt.setWindowIcon(self.icon)
        self.store = SettingsStore()
        self.settings = self.store.load()
        self.conversation = Conversation()
        self.pet = PetWindow(self.settings.pet_height)
        if self.settings.position_x is not None:
            self.pet.move(self.settings.position_x, self.settings.position_y)
        else:
            screen = self.qt.primaryScreen().availableGeometry()
            self.pet.move(
                screen.right() - self.pet.width() - 40,
                screen.bottom() - self.pet.height() - 40,
            )
        self.pet.ensure_visible()
        self.chat = ChatCard()
        self.chat.setWindowIcon(self.icon)
        self.pet.setWindowIcon(self.icon)
        self.pool = QThreadPool.globalInstance()
        self.startup = StartupManager()
        self._request_sequence = 0
        self._active_request_id = None
        self._jobs = {}
        self._build_menu()
        self.pet.clicked.connect(self.open_chat)
        self.pet.position_changed.connect(self._save_position)
        self.pet.context_menu_requested.connect(self.menu.exec)
        self.chat.message_submitted.connect(self.send_message)
        self.chat.stop_requested.connect(self.stop_response)
        self.pet.show()

    def _build_menu(self):
        self.menu = QMenu()
        chat_action = self.menu.addAction("打开聊天")
        chat_action.triggered.connect(self.open_chat)
        settings_action = self.menu.addAction("设置")
        settings_action.triggered.connect(self.open_settings)
        startup = QAction("开机启动", self.menu, checkable=True)
        startup.setChecked(self.startup.is_enabled())
        startup.toggled.connect(self._toggle_startup)
        self.menu.addAction(startup)
        self.menu.addSeparator()
        about = self.menu.addAction("关于菲菲")
        about.triggered.connect(
            lambda: QMessageBox.information(
                None, "关于菲菲", "菲菲 Fry\n你的专属 AI 桌面宠物"
            )
        )
        quit_action = self.menu.addAction("退出")
        quit_action.triggered.connect(self.qt.quit)
        self.tray = QSystemTrayIcon(self.icon, self.qt)
        self.tray.setToolTip("菲菲 Fry")
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(
            lambda reason: self.open_chat()
            if reason == QSystemTrayIcon.Trigger
            else None
        )
        self.tray.show()

    def open_chat(self):
        self.chat.place_near(self.pet.frameGeometry())
        self.chat.show()
        self.chat.raise_()
        self.chat.activateWindow()
        self.chat.input.setFocus()

    def send_message(self, text: str):
        if self._active_request_id is not None:
            return
        self.conversation.append("user", text)
        self.chat.begin_response()
        self.pet.set_action("talk")
        self._request_sequence += 1
        request_id = self._request_sequence
        self._active_request_id = request_id
        client = DeepSeekClient(
            self.settings.api_key,
            self.settings.api_base_url,
            self.settings.api_model,
        )
        job = ChatJob(
            request_id,
            client,
            self.conversation.messages(self.settings.system_prompt),
        )
        self._jobs[request_id] = job
        job.signals.chunk.connect(self._stream_chunk)
        job.signals.succeeded.connect(self._request_succeeded)
        job.signals.failed.connect(self._request_failed)
        job.signals.cancelled.connect(self._request_cancelled)
        self.pool.start(job)

    def stop_response(self):
        request_id = self._active_request_id
        if request_id is None:
            return
        job = self._jobs.get(request_id)
        if job is not None:
            job.cancel()
        self._active_request_id = None
        self.chat.stop_response()
        self.pet.set_action("idle")

    def _stream_chunk(self, request_id: int, kind: str, text: str):
        if request_id != self._active_request_id:
            return
        if kind == "reasoning":
            self.chat.append_reasoning(text)
        elif kind == "content":
            self.chat.append_reply(text)

    def _request_succeeded(self, request_id: int, answer: str):
        self._jobs.pop(request_id, None)
        if request_id != self._active_request_id:
            return
        self._active_request_id = None
        self.conversation.append("assistant", answer)
        self.chat.finish_response()
        self.pet.set_action("idle")

    def _request_failed(self, request_id: int, text: str):
        self._jobs.pop(request_id, None)
        if request_id != self._active_request_id:
            return
        self._active_request_id = None
        self.chat.show_error(text)
        self.pet.set_action("idle")

    def _request_cancelled(self, request_id: int):
        self._jobs.pop(request_id, None)

    def open_settings(self):
        dialog = SettingsDialog(self.settings)
        dialog.settings_saved.connect(self._apply_settings)
        dialog.exec()

    def _apply_settings(self, settings):
        self.settings = settings
        self.pet.set_pet_height(settings.pet_height)
        self.store.save(settings)

    def _save_position(self, point):
        self.settings = replace(
            self.settings, position_x=point.x(), position_y=point.y()
        )
        self.store.save(self.settings)

    def _toggle_startup(self, enabled: bool):
        try:
            self.startup.set_enabled(enabled)
            self.settings = replace(self.settings, startup_enabled=enabled)
            self.store.save(self.settings)
        except OSError as exc:
            QMessageBox.warning(None, "开机启动", f"设置失败：{exc}")

    def run(self) -> int:
        return self.qt.exec()
