from pathlib import Path

from aipet.paths import resource_path


def test_application_icon_resources_exist():
    assert resource_path("assets/app_icon.jpg").is_file()
    assert resource_path("assets/app_icon.ico").is_file()


def test_packaging_uses_and_bundles_application_icon():
    root = Path(__file__).parents[1]
    spec = (root / "packaging/aipet.spec").read_text(encoding="utf-8")
    assert 'icon=str(project / "assets/app_icon.ico")' in spec
    assert '(str(project / "assets"), "assets")' in spec

