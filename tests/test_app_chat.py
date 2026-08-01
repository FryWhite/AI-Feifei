from types import SimpleNamespace

from aipet.app import AIPetApplication
from aipet.conversation import Conversation


class FakeChat:
    def __init__(self):
        self.reasoning = ""
        self.reply = ""
        self.finished = 0
        self.stopped = 0
        self.errors = []

    def append_reasoning(self, text):
        self.reasoning += text

    def append_reply(self, text):
        self.reply += text

    def finish_response(self):
        self.finished += 1

    def stop_response(self):
        self.stopped += 1

    def show_error(self, text):
        self.errors.append(text)


class FakePet:
    def __init__(self):
        self.actions = []

    def set_action(self, action):
        self.actions.append(action)


def make_application():
    app = AIPetApplication.__new__(AIPetApplication)
    app.chat = FakeChat()
    app.pet = FakePet()
    app.conversation = Conversation()
    app._active_request_id = 3
    app._jobs = {3: SimpleNamespace(cancel=lambda: None)}
    return app


def test_current_request_streams_and_complete_reply_enters_context():
    app = make_application()
    app.conversation.append("user", "你好")

    app._stream_chunk(3, "reasoning", "想一想")
    app._stream_chunk(3, "content", "你好呀")
    app._request_succeeded(3, "你好呀")

    assert app.chat.reasoning == "想一想"
    assert app.chat.reply == "你好呀"
    assert app.chat.finished == 1
    assert app.conversation.messages("角色")[-1] == {
        "role": "assistant",
        "content": "你好呀",
    }
    assert app._active_request_id is None


def test_stopped_request_keeps_partial_ui_but_not_assistant_context():
    app = make_application()
    app.conversation.append("user", "复杂问题")
    cancelled = []
    app._jobs[3] = SimpleNamespace(cancel=lambda: cancelled.append(True))
    app._stream_chunk(3, "content", "半截回答")

    app.stop_response()
    app._request_succeeded(3, "半截回答")

    assert cancelled == [True]
    assert app.chat.reply == "半截回答"
    assert app.chat.stopped == 1
    assert app.conversation.messages("角色")[-1] == {
        "role": "user",
        "content": "复杂问题",
    }
    assert app.chat.finished == 0


def test_late_chunks_from_stale_request_are_ignored():
    app = make_application()
    app._active_request_id = 4

    app._stream_chunk(3, "content", "迟到")
    app._request_failed(3, "迟到错误")

    assert app.chat.reply == ""
    assert app.chat.errors == []
