from aipet.settings import AppSettings, SettingsStore


def test_defaults_match_product_design(tmp_path):
    settings = SettingsStore(tmp_path / "settings.json").load()
    assert settings.pet_height == 240
    assert settings.always_on_top is True
    assert settings.api_base_url == "https://api.deepseek.com"
    assert settings.api_model == "deepseek-v4-flash"
    assert settings.api_key == ""


def test_settings_round_trip(tmp_path):
    store = SettingsStore(tmp_path / "settings.json")
    expected = AppSettings(
        pet_height=320,
        position_x=120,
        position_y=80,
        always_on_top=False,
        startup_enabled=True,
        api_base_url="https://example.test",
        api_model="test-model",
        api_key="secret",
    )
    store.save(expected)
    assert store.load() == expected


def test_malformed_settings_fall_back_to_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("{broken", encoding="utf-8")
    assert SettingsStore(path).load() == AppSettings()


def test_saved_character_prompt_is_migrated_to_current_builtin_prompt(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(
        '{"api_key":"keep-me","system_prompt":"old prompt","character_name":"old"}',
        encoding="utf-8",
    )
    settings = SettingsStore(path).load()
    assert settings.api_key == "keep-me"
    assert settings.character_name == AppSettings().character_name
    assert settings.system_prompt == AppSettings().system_prompt
