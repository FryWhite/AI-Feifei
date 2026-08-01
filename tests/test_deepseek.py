from types import SimpleNamespace
from threading import Event

import pytest

from aipet.deepseek import ChatError, DeepSeekClient


def test_missing_key_is_reported_without_network():
    with pytest.raises(ChatError) as error:
        DeepSeekClient("", "https://api.deepseek.com", "deepseek-v4-flash").chat([])
    assert error.value.kind == "missing_key"


def test_extracts_reply_from_injected_sdk():
    response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="你好呀~"))]
    )
    sdk = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(create=lambda **kwargs: response)
        )
    )
    client = DeepSeekClient("key", "https://api.deepseek.com", "model", sdk=sdk)
    assert client.chat([{"role": "user", "content": "hi"}]) == "你好呀~"


class FakeStream:
    def __init__(self, chunks):
        self.chunks = chunks
        self.closed = False

    def __iter__(self):
        return iter(self.chunks)

    def close(self):
        self.closed = True


def test_chat_stream_yields_reasoning_and_answer_without_disabling_thinking():
    stream = FakeStream(
        [
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        delta=SimpleNamespace(reasoning_content="先想想", content=None)
                    )
                ]
            ),
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        delta=SimpleNamespace(reasoning_content=None, content="好哒！")
                    )
                ]
            ),
        ]
    )
    captured = {}

    def create(**kwargs):
        captured.update(kwargs)
        return stream

    sdk = SimpleNamespace(
        chat=SimpleNamespace(completions=SimpleNamespace(create=create))
    )
    client = DeepSeekClient("key", "https://api.deepseek.com", "model", sdk=sdk)

    assert list(client.chat_stream([{"role": "user", "content": "hi"}], Event())) == [
        ("reasoning", "先想想"),
        ("content", "好哒！"),
    ]
    assert captured["stream"] is True
    assert "thinking" not in captured


def test_chat_stream_closes_response_when_cancelled():
    cancelled = Event()
    stream = FakeStream([])

    def chunks():
        yield SimpleNamespace(
            choices=[
                SimpleNamespace(
                    delta=SimpleNamespace(reasoning_content="一", content=None)
                )
            ]
        )
        cancelled.set()
        yield SimpleNamespace(
            choices=[
                SimpleNamespace(
                    delta=SimpleNamespace(reasoning_content="不应出现", content=None)
                )
            ]
        )

    stream.chunks = chunks()
    sdk = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(create=lambda **kwargs: stream)
        )
    )
    client = DeepSeekClient("key", "https://api.deepseek.com", "model", sdk=sdk)

    assert list(client.chat_stream([], cancelled)) == [("reasoning", "一")]
    assert stream.closed is True
