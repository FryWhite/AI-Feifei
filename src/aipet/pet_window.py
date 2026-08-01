from __future__ import annotations

from PySide6.QtCore import QPoint, Qt, QTimer, Signal
from PySide6.QtGui import QMouseEvent, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QWidget

from .animation import AnimationState, discover_frames


class PetWindow(QWidget):
    clicked = Signal()
    position_changed = Signal(QPoint)
    context_menu_requested = Signal(QPoint)

    def __init__(self, pet_height: int = 240, parent=None):
        super().__init__(parent)
        self.pet_height = pet_height
        self._press_global: QPoint | None = None
        self._window_at_press: QPoint | None = None
        self._dragged = False
        self._actions: dict[str, list[QPixmap]] = {}
        self._states: dict[str, AnimationState] = {}
        for name, duration, loop in (
            ("idle", 450, True),
            ("click", 120, False),
            ("talk", 180, True),
        ):
            frames = [QPixmap(str(path)) for path in discover_frames(name)]
            self._actions[name] = frames
            self._states[name] = AnimationState(len(frames), duration, loop)
        self._action = "idle"
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint
        )
        self._resize_for_frames()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(33)

    def _resize_for_frames(self):
        widest = max(
            round(frame.width() * self.pet_height / frame.height())
            for frames in self._actions.values()
            for frame in frames
        )
        self.resize(widest, self.pet_height)

    def set_action(self, name: str):
        self._action = name
        self._states[name].reset()
        self.update()

    def set_pet_height(self, height: int):
        self.pet_height = height
        self._resize_for_frames()
        self.update()

    def _tick(self):
        done = self._states[self._action].advance(self._timer.interval())
        if done and self._action == "click":
            self.set_action("idle")
        self.update()

    def paintEvent(self, event):
        frame = self._actions[self._action][self._states[self._action].frame_index]
        scaled = frame.scaled(
            self.width(), self.pet_height, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        painter = QPainter(self)
        painter.drawPixmap((self.width() - scaled.width()) // 2, self.height() - scaled.height(), scaled)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self._press_global = event.globalPosition().toPoint()
            self._window_at_press = self.pos()
            self._dragged = False
            event.accept()
        elif event.button() == Qt.RightButton:
            self.context_menu_requested.emit(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._press_global is not None and event.buttons() & Qt.LeftButton:
            delta = event.globalPosition().toPoint() - self._press_global
            if delta.manhattanLength() >= QApplication.startDragDistance():
                self._dragged = True
            if self._dragged:
                self.move(self._window_at_press + delta)
                event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton and self._press_global is not None:
            if self._dragged:
                self.ensure_visible()
                self.position_changed.emit(self.pos())
            else:
                self.set_action("click")
                self.clicked.emit()
            self._press_global = None

    def ensure_visible(self):
        screen = QApplication.screenAt(self.frameGeometry().center()) or QApplication.primaryScreen()
        area = screen.availableGeometry()
        visible = 32
        x = min(max(self.x(), area.left() - self.width() + visible), area.right() - visible)
        y = min(max(self.y(), area.top() - self.height() + visible), area.bottom() - visible)
        self.move(x, y)

