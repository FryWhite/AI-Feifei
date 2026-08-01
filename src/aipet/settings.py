from __future__ import annotations

import json
import os
import tempfile
from dataclasses import asdict, dataclass, fields
from pathlib import Path

from platformdirs import user_config_path

from .character import CHARACTER_NAME, SYSTEM_PROMPT


@dataclass(frozen=True)
class AppSettings:
    pet_height: int = 240
    position_x: int | None = None
    position_y: int | None = None
    always_on_top: bool = True
    startup_enabled: bool = False
    api_base_url: str = "https://api.deepseek.com"
    api_model: str = "deepseek-v4-flash"
    api_key: str = ""
    character_name: str = CHARACTER_NAME
    system_prompt: str = SYSTEM_PROMPT


class SettingsStore:
    def __init__(self, path: Path | None = None):
        self.path = path or user_config_path("AI-Feifei", appauthor=False) / "settings.json"

    def load(self) -> AppSettings:
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            allowed = {field.name for field in fields(AppSettings)}
            saved = {key: value for key, value in raw.items() if key in allowed}
            saved["character_name"] = CHARACTER_NAME
            saved["system_prompt"] = SYSTEM_PROMPT
            return AppSettings(**saved)
        except (OSError, ValueError, TypeError):
            return AppSettings()

    def save(self, settings: AppSettings) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary = tempfile.mkstemp(
            prefix="settings-", suffix=".tmp", dir=self.path.parent
        )
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                json.dump(asdict(settings), handle, ensure_ascii=False, indent=2)
            os.replace(temporary, self.path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
