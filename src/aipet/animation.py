from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .paths import resource_path


def discover_frames(action: str, actions_root: Path | None = None) -> list[Path]:
    folder = (actions_root or resource_path("actions")) / action
    pattern = re.compile(rf"^{re.escape(action)}_(\d+)\.png$", re.IGNORECASE)
    numbered = []
    if folder.is_dir():
        for path in folder.iterdir():
            match = pattern.match(path.name)
            if match:
                numbered.append((int(match.group(1)), path))
    numbered.sort()
    if not numbered:
        raise FileNotFoundError(f"No frames found for action: {action}")
    indexes = [index for index, _ in numbered]
    if indexes != list(range(len(indexes))):
        raise ValueError(f"Frame numbers for {action} must be continuous from zero")
    return [path for _, path in numbered]


@dataclass
class AnimationState:
    frame_count: int
    frame_duration_ms: int
    loop: bool = True
    frame_index: int = 0
    _elapsed_ms: int = 0

    def __post_init__(self) -> None:
        if self.frame_count < 1 or self.frame_duration_ms < 1:
            raise ValueError("Animation needs frames and a positive duration")

    def advance(self, elapsed_ms: int) -> bool:
        self._elapsed_ms += max(0, elapsed_ms)
        steps, self._elapsed_ms = divmod(self._elapsed_ms, self.frame_duration_ms)
        if not steps:
            return False
        target = self.frame_index + steps
        if self.loop:
            self.frame_index = target % self.frame_count
            return False
        if target >= self.frame_count:
            self.frame_index = self.frame_count - 1
            return True
        self.frame_index = target
        return False

    def reset(self) -> None:
        self.frame_index = 0
        self._elapsed_ms = 0

