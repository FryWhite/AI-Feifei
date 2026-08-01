from PySide6.QtCore import QEvent, QRect, Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class ChatCard(QWidget):
    message_submitted = Signal(str)
    stop_requested = Signal()

    def __init__(self):
        super().__init__()
        self._busy = False
        self._reasoning = ""
        self._reply = ""
        self.setWindowFlags(Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setObjectName("chatCard")
        self.resize(430, 520)

        self.title = QLabel("菲菲 Fry")
        self.title.setObjectName("title")
        self.status = QLabel("在线")
        self.status.setObjectName("status")
        close = QPushButton("×")
        close.setObjectName("closeButton")
        close.setFixedSize(30, 30)

        header = QHBoxLayout()
        header.addWidget(self.title)
        header.addWidget(self.status)
        header.addStretch()
        header.addWidget(close)

        self.messages = QWidget()
        self.message_layout = QVBoxLayout(self.messages)
        self.message_layout.setContentsMargins(10, 10, 10, 10)
        self.message_layout.setSpacing(12)
        self.message_layout.addStretch()
        self.scroll = QScrollArea()
        self.scroll.setObjectName("messageScroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setWidget(self.messages)

        self.input = QPlainTextEdit()
        self.input.setObjectName("chatInput")
        self.input.setPlaceholderText("和菲菲说点什么吧…  Ctrl+Enter 发送")
        self.input.setMaximumHeight(84)
        self.input.installEventFilter(self)
        self.send = QPushButton("发送")
        self.send.setObjectName("sendButton")
        self.send.setMinimumWidth(96)

        composer = QHBoxLayout()
        composer.addWidget(self.input, 1)
        composer.addWidget(self.send)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 16)
        layout.setSpacing(12)
        layout.addLayout(header)
        layout.addWidget(self.scroll, 1)
        layout.addLayout(composer)

        self.reasoning_body = QWidget()
        self.reasoning_text = QPlainTextEdit()
        self.reply_text = QLabel()
        self.response_note = QLabel()

        self.send.clicked.connect(self._primary_action)
        close.clicked.connect(self.hide)
        self.setStyleSheet(
            "#chatCard{background:#fff8fc;border:2px solid #f1a8c8;border-radius:20px;}"
            "#title{font-weight:700;color:#a72f69;font-size:18px;}"
            "#status{color:#3e9b73;background:#e9f8f1;border-radius:9px;padding:3px 8px;}"
            "#closeButton{background:#f8dce9;color:#9d4770;border:0;border-radius:15px;font-size:19px;}"
            "#messageScroll{background:#fff;border:1px solid #f3d5e3;border-radius:14px;}"
            "#chatInput{background:#fff;color:#2f2430;border:1px solid #e8b8cf;border-radius:12px;padding:9px;}"
            "#sendButton{background:#e75f9c;color:white;border:0;border-radius:12px;padding:10px 16px;font-weight:700;}"
            "#sendButton:hover{background:#d84d8b;}"
            "#sendButton[busy='true']{background:#775c70;}"
            "QLabel{color:#2f2430;}"
        )

    def eventFilter(self, watched, event):
        if (
            watched is self.input
            and event.type() == QEvent.KeyPress
            and event.key() in (Qt.Key_Return, Qt.Key_Enter)
            and event.modifiers() & Qt.ControlModifier
        ):
            self._submit()
            return True
        return super().eventFilter(watched, event)

    def _primary_action(self):
        if self._busy:
            self.stop_requested.emit()
        else:
            self._submit()

    def _submit(self):
        text = self.input.toPlainText().strip()
        if text and not self._busy:
            self.input.clear()
            self.add_user_message(text)
            self.message_submitted.emit(text)

    def _add_bubble(self, text: str, user: bool) -> QLabel:
        bubble = QLabel(text)
        bubble.setTextFormat(Qt.PlainText)
        bubble.setWordWrap(True)
        bubble.setTextInteractionFlags(Qt.TextSelectableByMouse)
        bubble.setMaximumWidth(330)
        bubble.setStyleSheet(
            "background:#e85f9d;color:white;border-radius:13px;padding:9px 12px;"
            if user
            else "background:#fff0f7;color:#2f2430;border:1px solid #f1bfd5;border-radius:13px;padding:9px 12px;"
        )
        row = QHBoxLayout()
        if user:
            row.addStretch()
            row.addWidget(bubble)
        else:
            row.addWidget(bubble)
            row.addStretch()
        self.message_layout.insertLayout(self.message_layout.count() - 1, row)
        self._scroll_to_bottom()
        return bubble

    def add_user_message(self, text: str):
        self._add_bubble(text, user=True)

    def begin_response(self):
        self._busy = True
        self._reasoning = ""
        self._reply = ""
        self.send.setText("停止回答")
        self.send.setProperty("busy", True)
        self.send.style().unpolish(self.send)
        self.send.style().polish(self.send)
        self.input.setEnabled(False)
        self.status.setText("正在思考")

        block = QFrame()
        block.setStyleSheet(
            "QFrame{background:#faf7f9;border:1px solid #e7dde3;border-radius:12px;}"
        )
        block_layout = QVBoxLayout(block)
        self.reasoning_toggle = QPushButton("▾ 思考过程")
        self.reasoning_toggle.setStyleSheet(
            "text-align:left;background:transparent;color:#786a73;border:0;padding:4px;"
        )
        self.reasoning_body = QWidget()
        reasoning_layout = QVBoxLayout(self.reasoning_body)
        reasoning_layout.setContentsMargins(4, 0, 4, 4)
        self.reasoning_text = QPlainTextEdit()
        self.reasoning_text.setReadOnly(True)
        self.reasoning_text.setMaximumHeight(116)
        self.reasoning_text.setStyleSheet(
            "background:#f3eff2;color:#665b62;border:0;border-radius:8px;padding:7px;"
        )
        reasoning_layout.addWidget(self.reasoning_text)
        self.reply_text = QLabel()
        self.reply_text.setTextFormat(Qt.PlainText)
        self.reply_text.setWordWrap(True)
        self.reply_text.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.reply_text.setStyleSheet(
            "background:#fff0f7;color:#2f2430;border:1px solid #f1bfd5;border-radius:12px;padding:10px;"
        )
        self.reply_text.hide()
        self.response_note = QLabel()
        self.response_note.setStyleSheet("color:#9b7186;font-size:12px;padding-left:4px;")
        block_layout.addWidget(self.reasoning_toggle)
        block_layout.addWidget(self.reasoning_body)
        block_layout.addWidget(self.reply_text)
        block_layout.addWidget(self.response_note)
        self.message_layout.insertWidget(self.message_layout.count() - 1, block)
        self.reasoning_toggle.clicked.connect(self._toggle_reasoning)
        self._scroll_to_bottom()

    def _toggle_reasoning(self):
        visible = self.reasoning_body.isVisible()
        self.reasoning_body.setVisible(not visible)
        self.reasoning_toggle.setText(
            ("▾" if not visible else "▸") + " 思考过程"
        )

    def append_reasoning(self, text: str):
        self._reasoning += text
        self.reasoning_text.setPlainText(self._reasoning)
        self._scroll_to_bottom()

    def append_reply(self, text: str):
        if not self._reply:
            self.reasoning_body.hide()
            self.reasoning_toggle.setText("▸ 思考过程")
            self.reply_text.show()
            self.status.setText("正在回答")
        self._reply += text
        self.reply_text.setText(self._reply)
        self._scroll_to_bottom()

    def finish_response(self):
        self._set_idle()

    def stop_response(self):
        self.response_note.setText("回答已停止")
        self._set_idle()

    def show_error(self, text: str):
        self.response_note.setText(f"⚠ {text}")
        self.response_note.setStyleSheet("color:#b33;font-size:12px;padding-left:4px;")
        self._set_idle()

    def _set_idle(self):
        self._busy = False
        self.send.setText("发送")
        self.send.setProperty("busy", False)
        self.send.style().unpolish(self.send)
        self.send.style().polish(self.send)
        self.input.setEnabled(True)
        self.input.setFocus()
        self.status.setText("在线")
        self._scroll_to_bottom()

    def _scroll_to_bottom(self):
        QTimer.singleShot(
            0,
            lambda: self.scroll.verticalScrollBar().setValue(
                self.scroll.verticalScrollBar().maximum()
            ),
        )

    def place_near(self, pet_geometry: QRect):
        screen = self.screen().availableGeometry()
        gap = 10
        right = pet_geometry.right() + gap
        left = pet_geometry.left() - self.width() - gap
        x = right if right + self.width() <= screen.right() else left
        y = pet_geometry.bottom() - self.height()
        x = min(max(x, screen.left()), screen.right() - self.width() + 1)
        y = min(max(y, screen.top()), screen.bottom() - self.height() + 1)
        self.move(x, y)
