from __future__ import annotations

from collections import deque


class Conversation:
    def __init__(self, max_messages: int = 12):
        self._history: deque[dict[str, str]] = deque(maxlen=max_messages)

    def append(self, role: str, content: str) -> None:
        if role not in {"user", "assistant"}:
            raise ValueError("Conversation role must be user or assistant")
        self._history.append({"role": role, "content": content})

    def messages(self, system_prompt: str) -> list[dict[str, str]]:
        return [{"role": "system", "content": system_prompt}, *self._history]

    def clear(self) -> None:
        self._history.clear()

