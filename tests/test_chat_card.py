from PySide6.QtCore import Qt


def test_chat_card_switches_between_send_and_stop_states(qtbot):
    from aipet.chat_card import ChatCard

    card = ChatCard()
    qtbot.addWidget(card)

    card.begin_response()
    assert card.send.text() == "停止回答"
    assert card.input.isEnabled() is False
    assert card.status.text() == "正在思考"

    with qtbot.waitSignal(card.stop_requested, timeout=500):
        card.send.click()

    card.stop_response()
    assert card.send.text() == "发送"
    assert card.input.isEnabled() is True
    assert "回答已停止" in card.response_note.text()


def test_streaming_reasoning_and_reply_update_current_bubble(qtbot):
    from aipet.chat_card import ChatCard

    card = ChatCard()
    qtbot.addWidget(card)
    card.begin_response()

    card.append_reasoning("先分析")
    assert card.reasoning_text.toPlainText() == "先分析"
    assert card.reasoning_body.isVisibleTo(card) is True

    card.append_reply("你")
    card.append_reply("好呀")
    assert card.reply_text.text() == "你好呀"
    assert card.reasoning_body.isHidden() is True
    assert card.status.text() == "正在回答"

    card.finish_response()
    assert card.send.text() == "发送"
    assert card.input.isEnabled() is True
    assert card.status.text() == "在线"


def test_ctrl_enter_submits_message(qtbot):
    from aipet.chat_card import ChatCard

    card = ChatCard()
    qtbot.addWidget(card)
    card.input.setPlainText("测试消息")

    with qtbot.waitSignal(card.message_submitted, timeout=500) as signal:
        qtbot.keyClick(card.input, Qt.Key_Return, modifier=Qt.ControlModifier)

    assert signal.args == ["测试消息"]
    assert card.input.toPlainText() == ""


def test_chat_fields_explicitly_use_dark_text(qtbot):
    from aipet.chat_card import ChatCard

    card = ChatCard()
    qtbot.addWidget(card)
    compact_style = card.styleSheet().replace(" ", "").lower()
    assert "color:#2f2430" in compact_style
